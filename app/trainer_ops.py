# app/trainer_ops.py

from __future__ import annotations

from datetime import datetime, date

from app.db import get_cursor


# ========== Helper functions ==========

def _prompt_non_empty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Value cannot be empty. Please try again.")


def _parse_date(prompt: str) -> date:
    """
    Prompt until user enters a valid date in YYYY-MM-DD format.
    """
    while True:
        value = input(prompt).strip()
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD.")


def _parse_optional_date(prompt: str) -> date | None:
    """
    Prompt for date; blank returns None.
    """
    while True:
        value = input(prompt).strip()
        if value == "":
            return None
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD or leave blank.")


def _parse_time(prompt: str):
    """
    Prompt until user enters a valid time in HH:MM (24h) format.
    """
    while True:
        value = input(prompt).strip()
        try:
            return datetime.strptime(value, "%H:%M").time()
        except ValueError:
            print("Invalid time. Use HH:MM (24-hour).")


def _select_trainer() -> dict | None:
    """
    Let the user select a trainer by id or email.
    Returns row as dict or None.
    """
    print("\n--- Select Trainer ---")
    print("1) By trainer_id")
    print("2) By email")
    print("0) Cancel")
    choice = input("Choose an option: ").strip()

    if choice == "0":
        print("Cancelled.")
        return None

    if choice == "1":
        trainer_id_str = input("Enter trainer_id: ").strip()
        if not trainer_id_str.isdigit():
            print("Invalid trainer_id.")
            return None
        trainer_id = int(trainer_id_str)
        query = """
            SELECT trainer_id, first_name, last_name, email, phone, bio
            FROM trainer
            WHERE trainer_id = %s;
        """
        params = (trainer_id,)
    elif choice == "2":
        email = input("Enter trainer email: ").strip()
        query = """
            SELECT trainer_id, first_name, last_name, email, phone, bio
            FROM trainer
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
        print("No such trainer found.")
        return None

    print(
        f"Selected trainer [{row['trainer_id']}] "
        f"{row['first_name']} {row['last_name']} <{row['email']}>"
    )
    return row


def _select_member() -> dict | None:
    """
    Minimal member selector reused for trainer's member lookup.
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


# ========== Trainer Operations ==========

def set_trainer_availability():
    """
    Operation: Trainer sets availability.
    Inserts rows into trainer_availability (date, start_time, end_time, note).
    """
    print("\n=== Set Trainer Availability ===")
    trainer = _select_trainer()
    if trainer is None:
        return

    print("Enter availability slot:")
    avail_date = _parse_date("Date (YYYY-MM-DD): ")
    start_time = _parse_time("Start time (HH:MM, 24h): ")
    end_time = _parse_time("End time (HH:MM, 24h): ")

    if end_time <= start_time:
        print("End time must be after start time.")
        return

    note = input("Optional note: ").strip()

    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO trainer_availability
                (trainer_id, date, start_time, end_time, note)
            VALUES (%s, %s, %s, %s, %s);
            """,
            (trainer["trainer_id"], avail_date, start_time, end_time, note or None),
        )

    print("Availability slot saved.")


def view_trainer_schedule():
    """
    Operation: View trainer schedule using class_schedule_view (VIEW).
    Shows classes a trainer is teaching, optionally filtered by date.
    """
    print("\n=== View Trainer Schedule ===")
    trainer = _select_trainer()
    if trainer is None:
        return

    print("\nFilter options:")
    print("1) All classes")
    print("2) Classes on a specific date")
    choice = input("Choose an option: ").strip()

    params = [trainer["trainer_id"]]

    if choice == "2":
        d = _parse_date("Enter date (YYYY-MM-DD): ")
        filters = "AND date = %s"
        params.append(d)
    else:
        filters = ""

    with get_cursor(dict_results=True) as cur:
        cur.execute(
            f"""
            SELECT
                class_id,
                class_name,
                date,
                start_time,
                end_time,
                status,
                room_name,
                enrolled_count
            FROM class_schedule_view
            WHERE trainer_id = %s
            {filters}
            ORDER BY date, start_time;
            """,
            params,
        )
        rows = cur.fetchall()

    if not rows:
        print("No classes found for this trainer with the chosen filter.")
        return

    print(
        f"\nSchedule for {trainer['first_name']} {trainer['last_name']} "
        f"(trainer_id={trainer['trainer_id']}):"
    )
    for row in rows:
        print(
            f"[{row['class_id']}] {row['class_name']} on {row['date']} "
            f"{row['start_time']}–{row['end_time']} in {row['room_name']} "
            f"(Status: {row['status']}, Enrolled: {row['enrolled_count']})"
        )


def lookup_member_summary():
    """
    Operation: Trainer member lookup.
    Shows basic member info + most recent health metric (if any).
    """
    print("\n=== Member Lookup (Trainer) ===")
    member = _select_member()
    if member is None:
        return

    print(
        f"\nMember [{member['member_id']}] {member['first_name']} "
        f"{member['last_name']} <{member['email']}>"
    )
    print(f"Phone: {member['phone']}")
    print(f"Goal:  {member['goal']}")

    # Most recent health metric
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT
                recorded_at,
                weight_kg,
                body_fat_pct,
                resting_heart_rate,
                note
            FROM health_metric
            WHERE member_id = %s
            ORDER BY recorded_at DESC
            LIMIT 1;
            """,
            (member["member_id"],),
        )
        metric = cur.fetchone()

    if metric is None:
        print("\nNo health metrics recorded yet.")
        return

    print("\nMost recent health metric:")
    print(f"Recorded at:        {metric['recorded_at']}")
    print(f"Weight (kg):        {metric['weight_kg']}")
    print(f"Body fat (%):       {metric['body_fat_pct']}")
    print(f"Resting HR (bpm):   {metric['resting_heart_rate']}")
    print(f"Note:               {metric['note']}")
