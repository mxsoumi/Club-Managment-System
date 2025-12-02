# app/admin_ops.py

from __future__ import annotations

from datetime import datetime, date, time

from app.db import get_cursor


# ========== Helper functions ==========

def _prompt_non_empty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Value cannot be empty. Please try again.")


def _parse_date(prompt: str) -> date:
    while True:
        value = input(prompt).strip()
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD.")


def _parse_time(prompt: str) -> time:
    while True:
        value = input(prompt).strip()
        try:
            return datetime.strptime(value, "%H:%M").time()
        except ValueError:
            print("Invalid time. Use HH:MM (24-hour).")


def _parse_int(prompt: str) -> int:
    while True:
        value = input(prompt).strip()
        try:
            return int(value)
        except ValueError:
            print("Invalid number. Please enter an integer.")


def _select_admin() -> dict | None:
    """
    Select an admin_staff row by id or email.
    """
    print("\n--- Select Admin Staff ---")
    print("1) By admin_id")
    print("2) By email")
    print("0) Cancel")
    choice = input("Choose an option: ").strip()

    if choice == "0":
        print("Cancelled.")
        return None

    if choice == "1":
        admin_id_str = input("Enter admin_id: ").strip()
        if not admin_id_str.isdigit():
            print("Invalid admin_id.")
            return None
        admin_id = int(admin_id_str)
        query = """
            SELECT admin_id, first_name, last_name, email, role_title
            FROM admin_staff
            WHERE admin_id = %s;
        """
        params = (admin_id,)
    elif choice == "2":
        email = input("Enter admin email: ").strip()
        query = """
            SELECT admin_id, first_name, last_name, email, role_title
            FROM admin_staff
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
        print("No such admin found.")
        return None

    print(
        f"Selected admin [{row['admin_id']}] "
        f"{row['first_name']} {row['last_name']} <{row['email']}> "
        f"({row['role_title']})"
    )
    return row


def _select_trainer() -> dict | None:
    """
    List trainers and select one by id.
    """
    print("\n--- Available Trainers ---")
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT trainer_id, first_name, last_name, email
            FROM trainer
            ORDER BY trainer_id;
            """
        )
        rows = cur.fetchall()

    if not rows:
        print("No trainers found. You must insert trainers first.")
        return None

    for row in rows:
        print(
            f"[{row['trainer_id']}] {row['first_name']} {row['last_name']} "
            f"<{row['email']}>"
        )

    trainer_id_str = input("Enter trainer_id (or blank to cancel): ").strip()
    if trainer_id_str == "":
        print("Cancelled.")
        return None
    if not trainer_id_str.isdigit():
        print("Invalid trainer_id.")
        return None
    trainer_id = int(trainer_id_str)

    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT trainer_id, first_name, last_name, email
            FROM trainer
            WHERE trainer_id = %s;
            """,
            (trainer_id,),
        )
        trainer = cur.fetchone()

    if trainer is None:
        print("No such trainer.")
        return None

    print(
        f"Selected trainer [{trainer['trainer_id']}] "
        f"{trainer['first_name']} {trainer['last_name']}."
    )
    return trainer


def _select_room() -> dict | None:
    """
    List rooms and select one by id.
    """
    print("\n--- Available Rooms ---")
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT room_id, name, building, floor, number, capacity
            FROM room
            ORDER BY room_id;
            """
        )
        rows = cur.fetchall()

    if not rows:
        print("No rooms found. You must insert rooms first.")
        return None

    for row in rows:
        loc = f"{row['building']} {row['floor']}-{row['number']}" if row["building"] else "n/a"
        print(
            f"[{row['room_id']}] {row['name']} (cap {row['capacity']}) — {loc}"
        )

    room_id_str = input("Enter room_id (or blank to cancel): ").strip()
    if room_id_str == "":
        print("Cancelled.")
        return None
    if not room_id_str.isdigit():
        print("Invalid room_id.")
        return None
    room_id = int(room_id_str)

    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT room_id, name, building, floor, number, capacity
            FROM room
            WHERE room_id = %s;
            """,
            (room_id,),
        )
        room = cur.fetchone()

    if room is None:
        print("No such room.")
        return None

    print(f"Selected room [{room['room_id']}] {room['name']}.")
    return room


def _select_equipment() -> dict | None:
    """
    List equipment and select one by id.
    """
    print("\n--- Equipment ---")
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT
                e.equipment_id,
                e.name,
                e.equipment_type,
                e.status,
                r.name AS room_name
            FROM equipment e
            JOIN room r ON e.room_id = r.room_id
            ORDER BY e.equipment_id;
            """
        )
        rows = cur.fetchall()

    if not rows:
        print("No equipment found.")
        return None

    for row in rows:
        print(
            f"[{row['equipment_id']}] {row['name']} ({row['equipment_type']}) "
            f"in {row['room_name']} — Status: {row['status']}"
        )

    eq_id_str = input("Enter equipment_id (or blank to cancel): ").strip()
    if eq_id_str == "":
        print("Cancelled.")
        return None
    if not eq_id_str.isdigit():
        print("Invalid equipment_id.")
        return None
    eq_id = int(eq_id_str)

    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT equipment_id, name, equipment_type, status
            FROM equipment
            WHERE equipment_id = %s;
            """,
            (eq_id,),
        )
        eq = cur.fetchone()

    if eq is None:
        print("No such equipment.")
        return None

    print(f"Selected equipment [{eq['equipment_id']}] {eq['name']}.")
    return eq


# ========== Admin Operations: Class Management ==========

def create_class_type():
    """
    Operation: Create a new class type.
    e.g., Cycling, Yoga, HIIT with a shared description.
    """
    print("\n=== Create Class Type ===")
    class_name = _prompt_non_empty("Class name (e.g., 'Cycling'): ")
    description = _prompt_non_empty("Description: ")

    # Check if it already exists
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            "SELECT class_name FROM class_type WHERE class_name = %s;",
            (class_name,),
        )
        existing = cur.fetchone()

    if existing is not None:
        print("A class_type with that name already exists.")
        return

    with get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO class_type (class_name, description)
            VALUES (%s, %s);
            """,
            (class_name, description),
        )

    print("Class type created.")


def create_class_session():
    """
    Operation: Create a new scheduled class.
    Uses existing class_type, trainer, room, and admin.
    """
    print("\n=== Create Class Session ===")
    admin = _select_admin()
    if admin is None:
        return

    # list available class types
    print("\n--- Existing Class Types ---")
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT class_name, description
            FROM class_type
            ORDER BY class_name;
            """
        )
        types = cur.fetchall()

    if not types:
        print("No class types found. You must create at least one class type first.")
        return

    for t in types:
        print(f"- {t['class_name']}: {t['description']}")

    class_name = _prompt_non_empty("Enter class_name from the list above: ")

    # ensure this class_name exists
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            "SELECT class_name FROM class_type WHERE class_name = %s;",
            (class_name,),
        )
        ct = cur.fetchone()

    if ct is None:
        print("No such class_name in class_type. Operation cancelled.")
        return

    trainer = _select_trainer()
    if trainer is None:
        return

    room = _select_room()
    if room is None:
        return

    d = _parse_date("Class date (YYYY-MM-DD): ")
    start = _parse_time("Start time (HH:MM 24h): ")
    end = _parse_time("End time (HH:MM 24h): ")

    if end <= start:
        print("End time must be after start time.")
        return

    status = _prompt_non_empty("Initial status (e.g., Scheduled): ")

    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            INSERT INTO class
                (class_name, date, start_time, end_time, status,
                 trainer_id, room_id, admin_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING class_id;
            """,
            (
                class_name,
                d,
                start,
                end,
                status,
                trainer["trainer_id"],
                room["room_id"],
                admin["admin_id"],
            ),
        )
        new_row = cur.fetchone()

    print(f"Class session created with class_id={new_row['class_id']}.")


def list_classes_admin():
    """
    Operation: List all classes using the class_schedule_view.
    This explicitly uses the VIEW object defined in DDL.
    """
    print("\n=== All Classes (from class_schedule_view) ===")
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT
                class_id,
                class_name,
                date,
                start_time,
                end_time,
                status,
                trainer_first_name,
                trainer_last_name,
                room_name,
                enrolled_count
            FROM class_schedule_view
            ORDER BY date, start_time;
            """
        )
        rows = cur.fetchall()

    if not rows:
        print("No classes found.")
        return

    for row in rows:
        print(
            f"[{row['class_id']}] {row['class_name']} on {row['date']} "
            f"{row['start_time']}–{row['end_time']} in {row['room_name']} "
            f"with {row['trainer_first_name']} {row['trainer_last_name']} "
            f"(Status: {row['status']}, Enrolled: {row['enrolled_count']})"
        )


# ========== Admin Operations: Equipment & Repairs ==========

def add_equipment():
    """
    Operation: Add a new piece of equipment to a room.
    """
    print("\n=== Add Equipment ===")
    room = _select_room()
    if room is None:
        return

    name = _prompt_non_empty("Equipment name (e.g., 'Treadmill #2'): ")
    eq_type = _prompt_non_empty("Equipment type (e.g., 'Treadmill'): ")
    status = _prompt_non_empty("Status (e.g., 'OK', 'NeedsService'): ")
    purchase_str = input("Purchase date (YYYY-MM-DD, optional): ").strip()
    serial = input("Serial number (optional): ").strip()

    purchase_date = None
    if purchase_str:
        try:
            purchase_date = datetime.strptime(purchase_str, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid purchase date format; ignoring purchase date.")

    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            INSERT INTO equipment
                (room_id, name, equipment_type, status, purchase_date, serial_number)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING equipment_id;
            """,
            (
                room["room_id"],
                name,
                eq_type,
                status,
                purchase_date,
                serial or None,
            ),
        )
        new_row = cur.fetchone()

    print(f"Equipment added with equipment_id={new_row['equipment_id']}.")


def create_repair_request():
    """
    Operation: Admin requests repair for equipment.
    Inserts into requests_repair with status and auto request_date.
    """
    print("\n=== Create Repair Request ===")
    admin = _select_admin()
    if admin is None:
        return

    equipment = _select_equipment()
    if equipment is None:
        return

    issue = _prompt_non_empty("Issue description: ")
    status = _prompt_non_empty("Initial status (e.g., 'Open'): ")

    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            INSERT INTO requests_repair
                (admin_id, equipment_id, issue_description, status)
            VALUES (%s, %s, %s, %s)
            RETURNING request_id;
            """,
            (
                admin["admin_id"],
                equipment["equipment_id"],
                issue,
                status,
            ),
        )
        new_row = cur.fetchone()

    print(f"Repair request created with request_id={new_row['request_id']}.")


def list_open_repairs():
    """
    Operation: List open / in-progress repair requests with equipment info.
    """
    print("\n=== Repair Requests (Open/InProgress) ===")
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT
                rr.request_id,
                rr.status,
                rr.request_date,
                rr.resolved_date,
                rr.issue_description,
                e.name AS equipment_name,
                e.equipment_type,
                a.first_name || ' ' || a.last_name AS admin_name
            FROM requests_repair rr
            JOIN equipment e ON rr.equipment_id = e.equipment_id
            LEFT JOIN admin_staff a ON rr.admin_id = a.admin_id
            WHERE rr.status IN ('Open', 'InProgress')
            ORDER BY rr.request_date DESC;
            """
        )
        rows = cur.fetchall()

    if not rows:
        print("No open or in-progress repair requests.")
        return

    for row in rows:
        print(
            f"[{row['request_id']}] {row['status']} for {row['equipment_name']} "
            f"({row['equipment_type']}) requested on {row['request_date']} "
            f"by {row['admin_name']} — {row['issue_description']}"
        )


def update_repair_status():
    """
    Operation: Update status (and optionally resolved_date) of a repair request.

    NOTE: If you set status to 'Closed' and choose NOT to set resolved_date here,
    the TRIGGER 'trg_set_resolved_date_when_closed' will automatically fill
    resolved_date with CURRENT_DATE.
    """
    print("\n=== Update Repair Request Status ===")
    # Show all requests
    with get_cursor(dict_results=True) as cur:
        cur.execute(
            """
            SELECT
                rr.request_id,
                rr.status,
                rr.request_date,
                rr.resolved_date,
                e.name AS equipment_name
            FROM requests_repair rr
            JOIN equipment e ON rr.equipment_id = e.equipment_id
            ORDER BY rr.request_date DESC;
            """
        )
        rows = cur.fetchall()

    if not rows:
        print("No repair requests found.")
        return

    for row in rows:
        print(
            f"[{row['request_id']}] {row['equipment_name']} "
            f"(Status: {row['status']}, Resolved: {row['resolved_date']}) "
            f"requested on {row['request_date']}"
        )

    req_id_str = input("Enter request_id to update (or blank to cancel): ").strip()
    if req_id_str == "":
        print("Cancelled.")
        return
    if not req_id_str.isdigit():
        print("Invalid request_id.")
        return
    request_id = int(req_id_str)

    new_status = _prompt_non_empty("New status (e.g., 'Open', 'InProgress', 'Closed'): ")
    set_resolved = input(
        "Set resolved_date to NOW in application code? (y/n): "
    ).strip().lower()

    with get_cursor() as cur:
        if set_resolved == "y":
            # Application explicitly sets resolved_date; trigger sees non-NULL and leaves it.
            cur.execute(
                """
                UPDATE requests_repair
                SET status = %s,
                    resolved_date = CURRENT_DATE
                WHERE request_id = %s;
                """,
                (new_status, request_id),
            )
        else:
            # Leave resolved_date as-is; if new_status='Closed', trigger will set today's date.
            cur.execute(
                """
                UPDATE requests_repair
                SET status = %s
                WHERE request_id = %s;
                """,
                (new_status, request_id),
            )

    print("Repair request updated.")
