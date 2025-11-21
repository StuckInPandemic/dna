"""Queries module implementing retrieval operations per specification.

Each method receives a live DB connection (pymysql) and returns list of dict rows.
Advanced features (quantity, quarantine, archival) require running schema_extension.sql.
"""

class Queries:

    # 1. Selection: Alchemist with best reputation given location pattern
    @staticmethod
    def best_alchemist_by_location(db, location_pattern):
        sql = """
            SELECT a.Vendor_ID, a.FName, a.LName, a.Reputation, s.Shop_Location
            FROM Alchemist a
            JOIN Shop s ON s.Shop_ID = a.Shop_ID
            WHERE s.Shop_Location LIKE %s
            ORDER BY a.Reputation DESC
            LIMIT 1;
        """
        with db.cursor() as cur:
            cur.execute(sql, (f"%{location_pattern}%",))
            return cur.fetchall()

    # 2. Selection: Catastrophic brewing attempts (optional King filter)
    @staticmethod
    def catastrophic_brewing_attempts(db, king_id=None):
        sql = """
            SELECT ba.Attempt_Number, ba.Troop_ID, ba.Recipe_ID, r.Validity, ba.Effect
            FROM Brewing_Attempt ba
            JOIN Recipe r ON r.Recipe_ID = ba.Recipe_ID
            JOIN Troop t ON t.Troop_ID = ba.Troop_ID
            WHERE (r.Validity = 'Invalid' OR ba.Effect = 'Catastrophic')
        """
        params = []
        if king_id is not None:
            sql += " AND t.King_ID = %s"
            params.append(king_id)
        with db.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    # 3. Projection: Display King_id for all troops
    @staticmethod
    def list_troop_kings(db):
        sql = """SELECT Troop_ID, King_ID FROM Troop ORDER BY Troop_ID;"""
        with db.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall()

    # 4. Projection: TransactionID and VendorID for all transactions of the day
    @staticmethod
    def transactions_on_date(db, date_str):  # date_str 'YYYY-MM-DD'
        sql = """
            SELECT Transaction_ID, Vendor_ID
            FROM Transactions
            WHERE DATE(Time_Stamp) = %s
            ORDER BY Transaction_ID;
        """
        with db.cursor() as cur:
            cur.execute(sql, (date_str,))
            return cur.fetchall()

    # 5. Aggregate: Total revenue per alchemist over a period (derived pricing by rarity if price columns missing)
    @staticmethod
    def total_revenue_per_alchemist(db, start_dt, end_dt):
        sql = """
        SELECT a.Vendor_ID, a.FName, a.LName,
               SUM(ing_rev + code_rev) AS Total_Revenue
        FROM (
            SELECT t.Vendor_ID,
                   COALESCE(SUM(
                     CASE si.Rarity
                       WHEN 'Common' THEN 50
                       WHEN 'Rare' THEN 120
                       WHEN 'Epic' THEN 250
                       WHEN 'Legendary' THEN 500
                       ELSE 80 END
                   ),0) AS ing_rev,
                   0 AS code_rev
            FROM Transactions t
            LEFT JOIN Ingredients_Bought ib ON ib.Transaction_ID = t.Transaction_ID AND ib.Vendor_ID = t.Vendor_ID
            LEFT JOIN Ingredients i ON i.Ingredient_Name = ib.Ingredient_Bought
            LEFT JOIN Shop_Item si ON si.Item_ID = i.ITEM_ID
            WHERE t.Time_Stamp BETWEEN %s AND %s
            GROUP BY t.Vendor_ID
            UNION ALL
            SELECT t.Vendor_ID,
                   0 AS ing_rev,
                   COALESCE(SUM(
                     CASE si2.Rarity
                       WHEN 'Common' THEN 80
                       WHEN 'Rare' THEN 180
                       WHEN 'Epic' THEN 400
                       WHEN 'Legendary' THEN 800
                       ELSE 100 END
                   ),0) AS code_rev
            FROM Transactions t
            LEFT JOIN Corrupted_Code_Bought ccb ON ccb.Transaction_ID = t.Transaction_ID AND ccb.Vendor_ID = t.Vendor_ID
            LEFT JOIN Corrupted_Code cc ON cc.Changes = ccb.Corrupted_Code_Bought
            LEFT JOIN Shop_Item si2 ON si2.Item_ID = cc.Item_ID
            WHERE t.Time_Stamp BETWEEN %s AND %s
            GROUP BY t.Vendor_ID
        ) rev
        JOIN Alchemist a ON a.Vendor_ID = rev.Vendor_ID
        GROUP BY a.Vendor_ID, a.FName, a.LName
        ORDER BY Total_Revenue DESC;
        """
        with db.cursor() as cur:
            cur.execute(sql, (start_dt, end_dt, start_dt, end_dt))
            return cur.fetchall()

    # 6. Aggregate: Count corrupted codes sold per troop
    @staticmethod
    def corrupted_code_count_per_troop(db):
        sql = """
            SELECT t.Troop_ID, COUNT(ccb.Corrupted_Code_Bought) AS Codes_Sold
            FROM Transactions t
            LEFT JOIN Corrupted_Code_Bought ccb ON ccb.Transaction_ID = t.Transaction_ID AND ccb.Vendor_ID = t.Vendor_ID
            GROUP BY t.Troop_ID
            ORDER BY Codes_Sold DESC;
        """
        with db.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall()

    # 7. Search: Fuzzy feature search using LIKE + SOUNDEX fallback
    @staticmethod
    def fuzzy_feature_search(db, feature_fragment):
        sql = """
            SELECT Item_ID, Changes, AffectingFeature, CodeLength
            FROM Corrupted_Code
            WHERE AffectingFeature LIKE %s OR SOUNDEX(AffectingFeature) = SOUNDEX(%s);
        """
        pattern = f"%{feature_fragment}%"
        with db.cursor() as cur:
            cur.execute(sql, (pattern, feature_fragment))
            return cur.fetchall()

    # 8. Search: Multi-field market transaction search
    @staticmethod
    def transaction_multi_search(db, item_type, troop_id=None, start_dt=None, end_dt=None):
        # item_type: 'ingredient' or 'code'
        base = """
            SELECT t.Transaction_ID, t.Troop_ID, t.Vendor_ID, t.Time_Stamp,
                   CASE WHEN %s = 'ingredient' THEN ib.Ingredient_Bought ELSE ccb.Corrupted_Code_Bought END AS Item
            FROM Transactions t
            LEFT JOIN Ingredients_Bought ib ON ib.Transaction_ID = t.Transaction_ID AND ib.Vendor_ID = t.Vendor_ID
            LEFT JOIN Corrupted_Code_Bought ccb ON ccb.Transaction_ID = t.Transaction_ID AND ccb.Vendor_ID = t.Vendor_ID
            WHERE (%s = 'ingredient' AND ib.Ingredient_Bought IS NOT NULL)
               OR (%s = 'code' AND ccb.Corrupted_Code_Bought IS NOT NULL)
        """
        filters = []
        params = [item_type, item_type, item_type]
        if troop_id is not None:
            filters.append("AND t.Troop_ID = %s")
            params.append(troop_id)
        if start_dt and end_dt:
            filters.append("AND t.Time_Stamp BETWEEN %s AND %s")
            params.extend([start_dt, end_dt])
        sql = base + "\n".join(filters) + "\nORDER BY t.Time_Stamp;"
        with db.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    # 9. Analysis: Ingredient shortage alert (requires Quantity column)
    @staticmethod
    def ingredient_shortage_alert(db, quantity_threshold):
        sql = """
            SELECT h.Ingredient_Name, SUM(h.Quantity) AS Total_Qty, COUNT(DISTINCT h.Vendor_ID) AS Vendors
            FROM Has_Stock h
            GROUP BY h.Ingredient_Name
            HAVING SUM(h.Quantity) < %s
            ORDER BY Total_Qty ASC;
        """
        with db.cursor() as cur:
            cur.execute(sql, (quantity_threshold,))
            return cur.fetchall()

    # 10. Analysis: High-Risk Buyer Profile (troops above risk threshold with optional King filter)
    @staticmethod
    def high_risk_buyer_profile(db, risk_threshold, king_id=None):
        sql = """
            SELECT tr.Troop_ID, tr.Risk, ccb.Corrupted_Code_Bought, ib.Ingredient_Bought
            FROM Troop tr
            LEFT JOIN Transactions t ON t.Troop_ID = tr.Troop_ID
            LEFT JOIN Corrupted_Code_Bought ccb ON ccb.Transaction_ID = t.Transaction_ID AND ccb.Vendor_ID = t.Vendor_ID
            LEFT JOIN Ingredients_Bought ib ON ib.Transaction_ID = t.Transaction_ID AND ib.Vendor_ID = t.Vendor_ID
            WHERE tr.Risk >= %s
        """
        params = [risk_threshold]
        if king_id is not None:
            sql += " AND tr.King_ID = %s"
            params.append(king_id)
        sql += "\n            ORDER BY tr.Risk DESC, tr.Troop_ID;"
        with db.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    # 11. Analysis: Alchemist market dominance report (sales breakdown)
    @staticmethod
    def alchemist_market_dominance_report(db, vendor_id):
        sql = """
            SELECT a.Vendor_ID, a.FName, a.LName,
                   COUNT(DISTINCT ib.Ingredient_Bought) AS Distinct_Ingredients,
                   COUNT(ib.Ingredient_Bought) AS Ingredient_Sales,
                   COUNT(ccb.Corrupted_Code_Bought) AS Code_Sales,
                   COUNT(DISTINCT ccb.Corrupted_Code_Bought) AS Distinct_Codes
            FROM Alchemist a
            LEFT JOIN Transactions t ON t.Vendor_ID = a.Vendor_ID
            LEFT JOIN Ingredients_Bought ib ON ib.Transaction_ID = t.Transaction_ID AND ib.Vendor_ID = t.Vendor_ID
            LEFT JOIN Corrupted_Code_Bought ccb ON ccb.Transaction_ID = t.Transaction_ID AND ccb.Vendor_ID = t.Vendor_ID
            WHERE a.Vendor_ID = %s
            GROUP BY a.Vendor_ID, a.FName, a.LName;
        """
        with db.cursor() as cur:
            cur.execute(sql, (vendor_id,))
            return cur.fetchall()

    # Utility: Valid recipes only (for King view)
    @staticmethod
    def list_valid_recipes(db):
        sql = """SELECT Recipe_ID, Potion_Name FROM Recipe WHERE Validity='Valid' ORDER BY Recipe_ID;"""
        with db.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall()

    # Utility: Ingredients in a recipe
    @staticmethod
    def recipe_ingredients(db, recipe_id):
        sql = """SELECT Ingredient_Name FROM Recipe_Ingredients WHERE Recipe_ID=%s ORDER BY Ingredient_Name;"""
        with db.cursor() as cur:
            cur.execute(sql, (recipe_id,))
            return cur.fetchall()
