"""Updates module implementing insertion, quarantine, and deletion operations.

Requires schema_extension.sql for quarantine and archival features.
"""

class Updates:

    # Insert a new recipe with validation; auto-compute validity (simple heuristic).
    @staticmethod
    def insert_recipe(db, recipe_id, potion_name, ingredient_names):
        # Validation steps:
        # 1. Ensure recipe_id not exists
        # 2. Ensure potion exists
        # 3. Ensure all ingredients exist
        # 4. No duplicate ingredients
        # 5. Validity heuristic: >=3 distinct ingredients -> 'Valid' else 'Invalid'
        if len(set(ingredient_names)) != len(ingredient_names):
            raise ValueError("Duplicate ingredients provided.")
        with db.cursor() as cur:
            cur.execute("SELECT 1 FROM Recipe WHERE Recipe_ID=%s", (recipe_id,))
            if cur.fetchone():
                raise ValueError("Recipe ID already exists.")
            cur.execute("SELECT 1 FROM Potion WHERE Potion_Name=%s", (potion_name,))
            if not cur.fetchone():
                raise ValueError("Potion does not exist.")
            # Ingredient existence check
            for ing in ingredient_names:
                cur.execute("SELECT 1 FROM Ingredients WHERE Ingredient_Name=%s", (ing,))
                if not cur.fetchone():
                    raise ValueError(f"Ingredient '{ing}' does not exist.")
            validity = 'Valid' if len(ingredient_names) >= 3 else 'Invalid'
            cur.execute(
                "INSERT INTO Recipe (Recipe_ID, Validity, Potion_Name) VALUES (%s,%s,%s)",
                (recipe_id, validity, potion_name)
            )
            for ing in ingredient_names:
                cur.execute(
                    "INSERT INTO Recipe_Ingredients (Recipe_ID, Ingredient_Name) VALUES (%s,%s)",
                    (recipe_id, ing)
                )
        db.commit()
        return {"Recipe_ID": recipe_id, "Validity": validity}

    # Quarantine alchemist: set Is_Quarantined, move stock, remove future transactions
    @staticmethod
    def quarantine_alchemist(db, vendor_id, reputation_threshold):
        with db.cursor() as cur:
            cur.execute("SELECT Reputation FROM Alchemist WHERE Vendor_ID=%s", (vendor_id,))
            row = cur.fetchone()
            if not row:
                raise ValueError("Alchemist not found.")
            if row['Reputation'] >= reputation_threshold:
                return {"status": "No action - reputation above threshold"}
            # Set quarantine
            cur.execute("UPDATE Alchemist SET Is_Quarantined=1 WHERE Vendor_ID=%s", (vendor_id,))
            # Move stock
            cur.execute("SELECT Ingredient_Name, Quantity FROM Has_Stock WHERE Vendor_ID=%s", (vendor_id,))
            stock_rows = cur.fetchall()
            for s in stock_rows:
                cur.execute(
                    "REPLACE INTO Quarantined_Stock (Vendor_ID, Ingredient_Name, Quantity) VALUES (%s,%s,%s)",
                    (vendor_id, s['Ingredient_Name'], s['Quantity'])
                )
            cur.execute("DELETE FROM Has_Stock WHERE Vendor_ID=%s", (vendor_id,))
            # Delete future-dated transactions (simulate cancellation)
            cur.execute("DELETE FROM Transactions WHERE Vendor_ID=%s AND Time_Stamp > NOW()", (vendor_id,))
        db.commit()
        return {"status": "Quarantined", "Vendor_ID": vendor_id, "moved_items": len(stock_rows)}

    # Delete corrupted code with archival
    @staticmethod
    def delete_corrupted_code(db, item_id):
        with db.cursor() as cur:
            # Fetch code
            cur.execute("SELECT Item_ID, Changes, AffectingFeature, CodeLength FROM Corrupted_Code WHERE Item_ID=%s", (item_id,))
            code_row = cur.fetchone()
            if not code_row:
                raise ValueError("Corrupted code not found.")
            # Archive code
            cur.execute(
                "INSERT INTO Archived_Corrupted_Code (Item_ID, Changes, AffectingFeature, CodeLength) VALUES (%s,%s,%s,%s)",
                (code_row['Item_ID'], code_row['Changes'], code_row['AffectingFeature'], code_row['CodeLength'])
            )
            # Archive purchases
            cur.execute(
                "SELECT ccb.Transaction_ID, ccb.Vendor_ID, ccb.Corrupted_Code_Bought, ccb.Code_Price FROM Corrupted_Code_Bought ccb JOIN Corrupted_Code cc ON cc.Changes = ccb.Corrupted_Code_Bought WHERE cc.Item_ID=%s",
                (item_id,)
            )
            buys = cur.fetchall()
            for b in buys:
                cur.execute(
                    "INSERT INTO Archived_Corrupted_Code_Bought (Transaction_ID, Vendor_ID, Corrupted_Code_Changes, Code_Price) VALUES (%s,%s,%s,%s)",
                    (b['Transaction_ID'], b['Vendor_ID'], b['Corrupted_Code_Bought'], b.get('Code_Price', 0.00))
                )
            # Delete purchase links
            cur.execute("DELETE FROM Corrupted_Code_Bought WHERE Corrupted_Code_Bought=%s", (code_row['Changes'],))
            # Delete code
            cur.execute("DELETE FROM Corrupted_Code WHERE Item_ID=%s", (item_id,))
        db.commit()
        return {"status": "Deleted & Archived", "Item_ID": item_id, "archived_sales": len(buys)}
