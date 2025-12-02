# app/member_ops.py

from __future__ import annotations

from datetime import date, datetime

from app.db import get_cursor


# ========== Helper functions ==========

def _prompt_non_empty(prompt: str) -> str:
    """
    Prompt until the user enters a non-empty string.
    """
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Value cannot be empty. Please try again.")


def _parse_optional_date(prompt: str) -> date | None:
    """
    Prompt for a date in YYYY-MM-DD format.
    Empty input returns None.
    """
    while True:
        value = input(prompt).strip()
        if value == "":
            return None
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD or leave blank.")


def _parse_optional_float(prompt: str) -> float | None:
    """
    Prompt for a float; empty input returns None.
    """
    while True:
        value = input(prompt).strip()
        if value == "":
            return None
        try:
            return float(value)
        except ValueError:
            print("Invalid number. Please enter a numeric value or leave blank.")


def _parse_optional_int(prompt: str) -> int | None:
    """
    Prompt for an int; empty input returns None.
    """
    while True:
        value = input(prompt).strip()
        if value == "":
            return None
        try:
            return int(value)
        except ValueError:
            print("Invalid integer. Please enter a whole number or leave blank.")


def _select_member() -> dict | None:
    """
    Let the user identify a member by ID or email.
    Returns a row as a dict (or None if not found / cancelled).
    """
    print("\n--- Select Member ---")
    print("1) By member_id")
    print("2) By email")
    print("0) Cancel")
    choice = input("Choose an option: ").strip()

    if choice == "0":
        print("Cancelled.")
        return None

    if choice == "1":
        member_id_str = input("Enter member_id: ").strip()
        if not member_id_str.isdigit():
            print("Invalid member_id.")
            return None
        member_id = int(member_id_str)
        query = """
            SELECT member_id, first_name, last_name, email, phone, goal
            FROM member
            WHERE member_id = %s;
        """
        params = (member_id,)
    elif choice == "2":
        email = input("Enter member email: ").strip()
        query = """
            SELECT member_id, first_name, last_name, email, phone, goal
            FROM member
            WHERE email = %s;
        """
        params = (email,)
    else:
        print("Invalid choice.")
        return None

    with get_cursor(dict_results=True) as cur:
        cur.execute(query, params)
        row = cur.fetchone()

    if row is None:
        print("No such member found.")
        return None

    print(
        f"Selected member [{row['member_id']}] "
        f"{row['first_name']} {row['last_name']} <{row['email']}>"
    )
    return row


def _select_class() -> dict | None:
    """
    Show scheduled classes and let user pick one by class_id.
    Returns a class row dict or None.
    """
    print("\n--- Available Classes (Scheduled) ---")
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
            WHERE c.status = 'Scheduled'
            ORDER BY c.date, c.start_time;
            """
        )
        rows = cur.fetchall()

    if not rows:
        print("No scheduled classes found.")
        return None

    for row in rows:
        print(
            f"[{row['class_id']}] {row['class_name']} on {row['date']} "
            f"{row['start_time']}–{row['end_time']} "
            f"with {row['trainer_first']} {row['trainer_last']} "
            f"in {row['room_name']}"
        )

    class_id_str = input("Enter class_id to select (or blank to cancel): ").strip()
    if class_id_str == "":
        print("Cancelled.")
        return None
    if not class_id_str.isdigit():
        print("Invalid class_id.")
        return None
    class_id = int(class_id_str)

    # Get the chosen class to confirm it exists
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT
                c.class_id,
                c.class_name,
                c.date,
                c.start_time,
                c.end_time,
                c.status
            FROM class c
            WHERE c.class_id = %s;
            """,
            (class_id,),
        )
        row = cur.fetchone()

    if row is None:
        print("No such class_id.")
        return None

    if row["status"] != "Scheduled":
        print(f"Class {row['class_id']} is not in 'Scheduled' status (status={row['status']}).")
        return None

    print(
        f"Selected class [{row['class_id']}] {row['class_name']} "
        f"on {row['date']} {row['start_time']}–{row['end_time']} "
        f"(status={row['status']})"
    )
    return row


# ========== Member Operations ==========

def register_member():
    """
    Operation: Member registration.
    Creates a new member row with unique email.
    """
    print("\n=== Member Registration ===")
    first_name = _prompt_non_empty("First name: ")
    last_name = _prompt_non_empty("Last name: ")
    email = _prompt_non_empty("Email: ")
    password = _prompt_non_empty("Password (will be stored as plain text hash placeholder): ")
    phone = input("Phone (optional): ").strip()
    dob = _parse_optional_date("Date of birth (YYYY-MM-DD, optional): ")
    goal = input("Fitness goal (optional): ").strip()

    # Check if email already exists
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            "SELECT member_id FROM member WHERE email = %s;",
            (email,),
        )
        existing = cur.fetchone()

    if existing is not None:
        print("A member with that email already exists "
              f"(member_id={existing['member_id']}).")
        return

    # Insert new member
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            INSERT INTO member (first_name, last_name, email, password_hash, phone, date_of_birth, goal)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING member_id;
            """,
            (first_name, last_name, email, password, phone or None, dob, goal or None),
        )
        new_row = cur.fetchone()

    print(f"Member registered successfully with member_id={new_row['member_id']}.")


def update_member_profile():
    """
    Operation: Member profile management.
    Allows updating first_name, last_name, phone, and goal.
    """
    print("\n=== Update Member Profile ===")
    member = _select_member()
    if member is None:
        return

    print("\nCurrent values (press Enter to keep current):")
    print(f"First name: {member['first_name']}")
    print(f"Last name:  {member['last_name']}")
    print(f"Phone:      {member['phone']}")
    print(f"Goal:       {member['goal']}")

    new_first = input(f"New first name [{member['first_name']}]: ").strip()
    new_last = input(f"New last name [{member['last_name']}]: ").strip()
    new_phone = input(f"New phone [{member['phone']}]: ").strip()
    new_goal = input(f"New goal [{member['goal']}]: ").strip()

    first_name = new_first if new_first != "" else member["first_name"]
    last_name = new_last if new_last != "" else member["last_name"]
    phone = new_phone if new_phone != "" else member["phone"]
    goal = new_goal if new_goal != "" else member["goal"]

    with get_cursor() as cur:
        cur.execute(
            """
            UPDATE member
            SET first_name = %s,
                last_name  = %s,
                phone      = %s,
                goal       = %s
            WHERE member_id = %s;
            """,
            (first_name, last_name, phone, goal, member["member_id"]),
        )

    print("Member profile updated.")


def add_health_metric():
    """
    Operation: Add a health metric for a member.
    Prompts for weight, body fat %, resting HR, note, and recorded_at.
    """
    print("\n=== Add Health Metric ===")
    member = _select_member()
    if member is None:
        return

    print("\nEnter health metrics (leave blank to skip a field).")

    rec_date = _parse_optional_date(
        "Recorded date (YYYY-MM-DD, blank = today): "
    )
    if rec_date is None:
        rec_date = date.today()

    weight = _parse_optional_float("Weight (kg, optional): ")
    body_fat = _parse_optional_float("Body fat % (optional): ")
    rhr = _parse_optional_int("Resting heart rate (bpm, optional): ")
    note = input("Note (optional): ").strip()

    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO health_metric
                (member_id, recorded_at, weight_kg, body_fat_pct, resting_heart_rate, note)
            VALUES (%s, %s, %s, %s, %s, %s);
            """,
            (
                member["member_id"],
                rec_date,
                weight,
                body_fat,
                rhr,
                note or None,
            ),
        )

    print("Health metric added.")


def register_for_class():
    """
    Operation: Class registration for a member.
    - Choose member
    - Show scheduled classes
    - Register the member for a class (if not already registered)
    """
    print("\n=== Register Member for Class ===")
    member = _select_member()
    if member is None:
        return

    cls = _select_class()
    if cls is None:
        return

    member_id = member["member_id"]
    class_id = cls["class_id"]

    # Check if already registered
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT 1
            FROM takes
            WHERE member_id = %s AND class_id = %s;
            """,
            (member_id, class_id),
        )
        already = cur.fetchone()

    if already is not None:
        print("Member is already registered for this class.")
        return

    # Insert registration with default registration_date and status="Registered"
    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO takes (member_id, class_id, attendance_status)
            VALUES (%s, %s, %s);
            """,
            (member_id, class_id, "Registered"),
        )

    print(
        f"Member {member_id} registered for class {class_id} "
        f"({cls['class_name']} on {cls['date']})."
    )
