# main_app.py

from db import Database
from getpass import getpass
from queries import Queries
from updates import Updates

def prompt_credentials():
    user = input("MySQL Username: ").strip()
    pwd = getpass("Password: ").strip()
    host = input("Host [localhost]: ").strip() or "localhost"
    dbname = input("Database [Phase_4]: ").strip() or "Phase_4"
    return user, pwd, host, dbname

def role_menu():
    print("\nSelect Role:")
    print("1. Developer")
    print("2. King")
    print("3. Troop")
    print("4. Alchemist")
    print("q. Quit")
    return input("Role choice: ").strip().lower()

def developer_menu():
    print("\n[Developer Menu]")
    print("1 Best alchemist by location")
    print("2 Catastrophic brewing attempts")
    print("3 List troop kings")
    print("4 Transactions on date")
    print("5 Total revenue per alchemist (range)")
    print("6 Corrupted code count per troop")
    print("7 Fuzzy feature search")
    print("8 Transaction multi search")
    print("9 Ingredient shortage alert")
    print("10 High-risk buyer profile")
    print("11 Alchemist market dominance report")
    print("12 Insert recipe")
    print("13 Quarantine alchemist")
    print("14 Delete corrupted code (archive)")
    print("b Back | q Quit")
    return input("Choice: ").strip().lower()

def king_menu():
    print("\n[King Menu]")
    print("1 Catastrophic brewing attempts")
    print("2 Valid recipes list")
    print("3 High-risk buyer profile")
    print("b Back | q Quit")
    return input("Choice: ").strip().lower()

def troop_menu():
    print("\n[Troop Menu]")
    print("1 Fuzzy feature search (corrupted code)")
    print("2 Transaction multi search")
    print("3 Ingredient shortage alert")
    print("b Back | q Quit")
    return input("Choice: ").strip().lower()

def alchemist_menu():
    print("\n[Alchemist Menu]")
    print("1 Total revenue (range)")
    print("2 Market dominance report")
    print("3 Ingredient shortage alert")
    print("b Back | q Quit")
    return input("Choice: ").strip().lower()

def print_rows(rows):
    if not rows:
        print("(No rows)")
        return
    for r in rows:
        print(r)

def main():
    user, pwd, host, dbname = prompt_credentials()
    db = Database(user, pwd, host, dbname)
    db.connect()
    if not db.conn:
        return
    while True:
        role = role_menu()
        if role == 'q':
            break
        if role == '1':  # Developer
            while True:
                choice = developer_menu()
                if choice in ('b','q'):
                    if choice == 'b':
                        break
                    else:
                        db.close()
                        return
                try:
                    if choice == '1':
                        loc = input("Location fragment: ")
                        print_rows(Queries.best_alchemist_by_location(db, loc))
                    elif choice == '2':
                        print_rows(Queries.catastrophic_brewing_attempts(db))
                    elif choice == '3':
                        print_rows(Queries.list_troop_kings(db))
                    elif choice == '4':
                        date_str = input("Date (YYYY-MM-DD): ")
                        print_rows(Queries.transactions_on_date(db, date_str))
                    elif choice == '5':
                        start_dt = input("Start (YYYY-MM-DD): ") + " 00:00:00"
                        end_dt = input("End (YYYY-MM-DD): ") + " 23:59:59"
                        print_rows(Queries.total_revenue_per_alchemist(db, start_dt, end_dt))
                    elif choice == '6':
                        print_rows(Queries.corrupted_code_count_per_troop(db))
                    elif choice == '7':
                        frag = input("Feature fragment: ")
                        print_rows(Queries.fuzzy_feature_search(db, frag))
                    elif choice == '8':
                        item_type = input("Type (ingredient/code): ").strip().lower()
                        troop = input("Troop_ID (blank for any): ").strip()
                        troop_id = int(troop) if troop else None
                        sd = input("Start date (YYYY-MM-DD blank skip): ").strip()
                        ed = input("End date (YYYY-MM-DD blank skip): ").strip()
                        start_dt = sd + " 00:00:00" if sd else None
                        end_dt = ed + " 23:59:59" if ed else None
                        print_rows(Queries.transaction_multi_search(db, item_type, troop_id, start_dt, end_dt))
                    elif choice == '9':
                        threshold = int(input("Quantity threshold: "))
                        print_rows(Queries.ingredient_shortage_alert(db, threshold))
                    elif choice == '10':
                        rth = int(input("Risk threshold: "))
                        print_rows(Queries.high_risk_buyer_profile(db, rth))
                    elif choice == '11':
                        vid = int(input("Vendor ID: "))
                        print_rows(Queries.alchemist_market_dominance_report(db, vid))
                    elif choice == '12':
                        rid = int(input("New Recipe ID: "))
                        potion = input("Potion Name: ")
                        ings = input("Ingredients comma-separated: ").split(',')
                        result = Updates.insert_recipe(db, rid, potion, [i.strip() for i in ings if i.strip()])
                        print(result)
                    elif choice == '13':
                        vid = int(input("Vendor ID: "))
                        rep_thr = int(input("Reputation threshold: "))
                        print(Updates.quarantine_alchemist(db, vid, rep_thr))
                    elif choice == '14':
                        item_id = int(input("Corrupted Code Item_ID: "))
                        print(Updates.delete_corrupted_code(db, item_id))
                    else:
                        print("Invalid choice.")
                except Exception as e:
                    print(f"Error: {e}")
        elif role == '2':  # King
            while True:
                choice = king_menu()
                if choice in ('b','q'):
                    if choice == 'b':
                        break
                    else:
                        db.close()
                        return
                try:
                    if choice == '1':
                        print_rows(Queries.catastrophic_brewing_attempts(db))
                    elif choice == '2':
                        print_rows(Queries.list_valid_recipes(db))
                    elif choice == '3':
                        rth = int(input("Risk threshold: "))
                        print_rows(Queries.high_risk_buyer_profile(db, rth))
                    else:
                        print("Invalid choice.")
                except Exception as e:
                    print(f"Error: {e}")
        elif role == '3':  # Troop
            while True:
                choice = troop_menu()
                if choice in ('b','q'):
                    if choice == 'b':
                        break
                    else:
                        db.close()
                        return
                try:
                    if choice == '1':
                        frag = input("Feature fragment: ")
                        print_rows(Queries.fuzzy_feature_search(db, frag))
                    elif choice == '2':
                        item_type = input("Type (ingredient/code): ").strip().lower()
                        troop = input("Troop_ID (blank for any): ").strip()
                        troop_id = int(troop) if troop else None
                        sd = input("Start date (YYYY-MM-DD blank skip): ").strip()
                        ed = input("End date (YYYY-MM-DD blank skip): ").strip()
                        start_dt = sd + " 00:00:00" if sd else None
                        end_dt = ed + " 23:59:59" if ed else None
                        print_rows(Queries.transaction_multi_search(db, item_type, troop_id, start_dt, end_dt))
                    elif choice == '3':
                        threshold = int(input("Quantity threshold: "))
                        print_rows(Queries.ingredient_shortage_alert(db, threshold))
                    else:
                        print("Invalid choice.")
                except Exception as e:
                    print(f"Error: {e}")
        elif role == '4':  # Alchemist
            while True:
                choice = alchemist_menu()
                if choice in ('b','q'):
                    if choice == 'b':
                        break
                    else:
                        db.close()
                        return
                try:
                    if choice == '1':
                        start_dt = input("Start (YYYY-MM-DD): ") + " 00:00:00"
                        end_dt = input("End (YYYY-MM-DD): ") + " 23:59:59"
                        print_rows(Queries.total_revenue_per_alchemist(db, start_dt, end_dt))
                    elif choice == '2':
                        vid = int(input("Vendor ID: "))
                        print_rows(Queries.alchemist_market_dominance_report(db, vid))
                    elif choice == '3':
                        threshold = int(input("Quantity threshold: "))
                        print_rows(Queries.ingredient_shortage_alert(db, threshold))
                    else:
                        print("Invalid choice.")
                except Exception as e:
                    print(f"Error: {e}")
        else:
            print("Invalid role.")
    db.close()

if __name__ == "__main__":
    main()
