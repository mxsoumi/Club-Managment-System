# app/main.py
"""
Entry point for the Health & Fitness Club Management CLI.

Run from the project root with:
    python -m app.main
"""

from app.db import get_cursor, test_connection
from app import member_ops, trainer_ops, admin_ops


# ========= Utility Views (for quick testing) =========

def list_members():
    print("\n=== Members ===")
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT member_id, first_name, last_name, email, goal
            FROM member
            ORDER BY last_name, first_name;
            """
        )
        rows = cur.fetchall()

    if not rows:
        print("No members found.")
        return

    for row in rows:
        print(
            f"[{row['member_id']}] {row['first_name']} {row['last_name']} "
            f"<{row['email']}> - Goal: {row['goal']}"
        )


def list_classes():
    print("\n=== Classes ===")
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT
                c.class_id,
                c.class_name,
                c.date,
                c.start_time,
                c.end_time,
                c.status,
                t.first_name AS trainer_first,
                t.last_name  AS trainer_last,
                r.name       AS room_name
            FROM class c
            JOIN trainer t ON c.trainer_id = t.trainer_id
            JOIN room r    ON c.room_id    = r.room_id
            ORDER BY c.date, c.start_time;
            """
        )
        rows = cur.fetchall()

    if not rows:
        print("No classes found.")
        return

    for row in rows:
        print(
            f"[{row['class_id']}] {row['class_name']} on {row['date']} "
            f"{row['start_time']}-{row['end_time']} "
            f"with {row['trainer_first']} {row['trainer_last']} in {row['room_name']} "
            f"(Status: {row['status']})"
        )


# ========= Role Menus =========

def member_menu():
    while True:
        print("\n=== Member Menu ===")
        print("1) Register new member")
        print("2) Update member profile")
        print("3) Add health metric")
        print("4) Register for a class")
        print("0) Back to main menu")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            member_ops.register_member()
        elif choice == "2":
            member_ops.update_member_profile()
        elif choice == "3":
            member_ops.add_health_metric()
        elif choice == "4":
            member_ops.register_for_class()
        elif choice == "0":
            break
        else:
            print("Invalid choice. Try again.")


def trainer_menu():
    while True:
        print("\n=== Trainer Menu ===")
        print("1) Set availability")
        print("2) View schedule")
        print("3) Lookup member summary")
        print("0) Back to main menu")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            trainer_ops.set_trainer_availability()
        elif choice == "2":
            trainer_ops.view_trainer_schedule()
        elif choice == "3":
            trainer_ops.lookup_member_summary()
        elif choice == "0":
            break
        else:
            print("Invalid choice. Try again.")


def admin_menu():
    while True:
        print("\n=== Admin Menu ===")
        print("1) Create class type")
        print("2) Create class session")
        print("3) List all classes (with enrollment)")
        print("4) Add equipment")
        print("5) Create repair request")
        print("6) List open repair requests")
        print("7) Update repair request status")
        print("0) Back to main menu")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            admin_ops.create_class_type()
        elif choice == "2":
            admin_ops.create_class_session()
        elif choice == "3":
            admin_ops.list_classes_admin()
        elif choice == "4":
            admin_ops.add_equipment()
        elif choice == "5":
            admin_ops.create_repair_request()
        elif choice == "6":
            admin_ops.list_open_repairs()
        elif choice == "7":
            admin_ops.update_repair_status()
        elif choice == "0":
            break
        else:
            print("Invalid choice. Try again.")


# ========= Top-level Main Menu =========

def main_menu():
    while True:
        print("\n=== Health & Fitness Club Management ===")
        print("1) Member operations")
        print("2) Trainer operations")
        print("3) Admin operations")
        print("4) Test DB connection")
        print("5) Quick: list members")
        print("6) Quick: list classes")
        print("0) Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            member_menu()
        elif choice == "2":
            trainer_menu()
        elif choice == "3":
            admin_menu()
        elif choice == "4":
            test_connection()
        elif choice == "5":
            list_members()
        elif choice == "6":
            list_classes()
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main_menu()
