-- sql/DML.sql

-- =========================
-- ADMIN / TRAINER / MEMBER
-- =========================

INSERT INTO admin_staff (admin_id, first_name, last_name, email, password_hash, role_title)
VALUES
    (1, 'Alice', 'Admin',    'alice.admin@example.com',   'hashed_pw_alice', 'Front Desk'),
    (2, 'Bob',   'Manager',  'bob.manager@example.com',   'hashed_pw_bob',   'Operations Manager'),
    (3, 'Carol', 'Supervisor','carol.supervisor@example.com','hashed_pw_carol','Member Services');

INSERT INTO trainer (trainer_id, first_name, last_name, email, password_hash, phone, bio)
VALUES
    (1, 'Tom',   'Trainer',  'tom.trainer@example.com',   'hashed_pw_tom',   '6475551111',
        'Specializes in strength training and HIIT.'),
    (2, 'Tina',  'Coach',    'tina.coach@example.com',    'hashed_pw_tina',  '4165552222',
        'Yoga and mobility expert.'),
    (3, 'Sam',   'Spin',     'sam.spin@example.com',      'hashed_pw_sam',   '6475553333',
        'Cycling and endurance coach.');

INSERT INTO member (member_id, first_name, last_name, email, password_hash, phone, goal)
VALUES
    (1, 'Maya', 'Member',   'maya.member@example.com',   'hashed_pw_maya', '6471112233',
        'Lose 5kg and improve cardio.'),
    (2, 'Leo',  'Lifter',   'leo.lifter@example.com',    'hashed_pw_leo',  '4162223344',
        'Increase strength and muscle mass.'),
    (3, 'Sara', 'Stretch',  'sara.stretch@example.com',  'hashed_pw_sara', '6473334455',
        'Improve flexibility and reduce stress.');

-- =========
-- ROOMS
-- =========

INSERT INTO room (room_id, name, capacity, building, floor, number)
VALUES
    (1, 'Studio A',    20, 'Main',  1, '101'),
    (2, 'Studio B',    15, 'Main',  1, '102'),
    (3, 'Cardio Zone', 30, 'Annex', 2, '201');

-- =========
-- CLASS TYPES
-- =========

INSERT INTO class_type (class_name, description)
VALUES
    ('Cycling', 'High intensity indoor cycling class.'),
    ('Yoga',    'Relaxing yoga class focusing on flexibility and breathing.'),
    ('HIIT',    'High-Intensity Interval Training full-body workout.');

-- =========
-- EQUIPMENT
-- =========

INSERT INTO equipment (equipment_id, room_id, name, equipment_type, status, purchase_date, serial_number)
VALUES
    (1, 3, 'Treadmill #1', 'Treadmill', 'OK',           '2023-05-01', 'TRD-001'),
    (2, 3, 'Bike #1',      'Bike',      'NeedsService', '2022-09-15', 'BIK-101'),
    (3, 2, 'Yoga Mats',    'Mats',      'OK',           '2024-01-10', 'MAT-033');

-- =========
-- CLASSES (scheduled sessions)
-- =========

INSERT INTO class (class_id, class_name, date, start_time, end_time, status, trainer_id, room_id, admin_id)
VALUES
    (1, 'Cycling', '2025-03-10', '09:00:00', '09:45:00', 'Scheduled', 1, 1, 1),
    (2, 'Yoga',    '2025-03-10', '10:00:00', '11:00:00', 'Scheduled', 2, 2, 1),
    (3, 'HIIT',    '2025-03-11', '18:00:00', '18:45:00', 'Scheduled', 1, 1, 2);

-- =========
-- HEALTH METRICS
-- =========

INSERT INTO health_metric (metric_id, member_id, recorded_at, weight_kg, body_fat_pct, resting_heart_rate, note)
VALUES
    (1, 1, '2025-03-01', 70.5, 28.0, 72, 'Starting point.'),
    (2, 2, '2025-03-01', 82.0, 20.0, 68, 'Baseline check.'),
    (3, 3, '2025-03-02', 60.0, 25.0, 70, 'Wants to get more flexible.');

-- =========
-- TRAINER AVAILABILITY
-- =========

INSERT INTO trainer_availability (availability_id, trainer_id, date, start_time, end_time, note)
VALUES
    (1, 1, '2025-03-10', '08:00:00', '12:00:00', 'Morning block.'),
    (2, 1, '2025-03-11', '17:00:00', '20:00:00', 'Evening HIIT & cycling.'),
    (3, 2, '2025-03-10', '09:30:00', '13:00:00', 'Yoga & mobility.');

-- =========
-- REPAIR REQUESTS
-- =========

INSERT INTO requests_repair (request_id, admin_id, equipment_id, request_date, issue_description, status, resolved_date)
VALUES
    (1, 2, 2, '2025-03-05 10:30:00', 'Strange noise from flywheel.', 'Open',       NULL),
    (2, 1, 3, '2025-03-06 09:00:00', 'Some mats are torn, consider replacement.', 'InProgress', NULL),
    (3, 3, 1, '2025-03-07 16:15:00', 'Treadmill display flickers occasionally.',  'Open',       NULL);

-- =========
-- CLASS REGISTRATIONS (TAKES)
-- =========

INSERT INTO takes (member_id, class_id, registration_date, attendance_status)
VALUES
    (1, 1, '2025-03-01 12:00:00', 'Registered'),
    (1, 2, '2025-03-02 13:00:00', 'Registered'),
    (2, 3, '2025-03-03 14:00:00', 'Registered'),
    (3, 2, '2025-03-04 15:00:00', 'Registered');

-- =========
-- FIX SEQUENCES (so SERIAL nextval doesn't clash with our explicit IDs)
-- =========

SELECT setval('admin_staff_admin_id_seq',
              (SELECT COALESCE(MAX(admin_id), 1) FROM admin_staff));
SELECT setval('trainer_trainer_id_seq',
              (SELECT COALESCE(MAX(trainer_id), 1) FROM trainer));
SELECT setval('member_member_id_seq',
              (SELECT COALESCE(MAX(member_id), 1) FROM member));
SELECT setval('room_room_id_seq',
              (SELECT COALESCE(MAX(room_id), 1) FROM room));
SELECT setval('equipment_equipment_id_seq',
              (SELECT COALESCE(MAX(equipment_id), 1) FROM equipment));
SELECT setval('class_class_id_seq',
              (SELECT COALESCE(MAX(class_id), 1) FROM class));
SELECT setval('health_metric_metric_id_seq',
              (SELECT COALESCE(MAX(metric_id), 1) FROM health_metric));
SELECT setval('trainer_availability_availability_id_seq',
              (SELECT COALESCE(MAX(availability_id), 1) FROM trainer_availability));
SELECT setval('requests_repair_request_id_seq',
              (SELECT COALESCE(MAX(request_id), 1) FROM requests_repair));
