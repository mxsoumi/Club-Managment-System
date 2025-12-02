-- sql/DDL.sql

-- Drop tables in dependency order (child -> parent) to avoid FK errors
DROP TABLE IF EXISTS takes CASCADE;
DROP TABLE IF EXISTS requests_repair CASCADE;
DROP TABLE IF EXISTS trainer_availability CASCADE;
DROP TABLE IF EXISTS health_metric CASCADE;
DROP TABLE IF EXISTS class CASCADE;
DROP TABLE IF EXISTS class_type CASCADE;
DROP TABLE IF EXISTS equipment CASCADE;
DROP TABLE IF EXISTS room CASCADE;
DROP TABLE IF EXISTS admin_staff CASCADE;
DROP TABLE IF EXISTS trainer CASCADE;
DROP TABLE IF EXISTS member CASCADE;

-- =========================
-- MEMBER / TRAINER / ADMIN
-- =========================

CREATE TABLE member (
    member_id         SERIAL PRIMARY KEY,
    first_name        VARCHAR(50) NOT NULL,
    last_name         VARCHAR(50) NOT NULL,
    email             VARCHAR(255) NOT NULL UNIQUE,
    password_hash     TEXT        NOT NULL,
    phone             VARCHAR(20),
    date_of_birth     DATE,
    goal              TEXT,
    registration_date TIMESTAMP   NOT NULL DEFAULT NOW()
);

CREATE TABLE trainer (
    trainer_id    SERIAL PRIMARY KEY,
    first_name    VARCHAR(50) NOT NULL,
    last_name     VARCHAR(50) NOT NULL,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    phone         VARCHAR(20),
    bio           TEXT
);

CREATE TABLE admin_staff (
    admin_id      SERIAL PRIMARY KEY,
    first_name    VARCHAR(50) NOT NULL,
    last_name     VARCHAR(50) NOT NULL,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    role_title    VARCHAR(50) NOT NULL
);

-- =========
-- FACILITY
-- =========

CREATE TABLE room (
    room_id  SERIAL PRIMARY KEY,
    name     VARCHAR(50) NOT NULL,
    capacity INTEGER     NOT NULL CHECK (capacity >= 0),
    building VARCHAR(50),
    floor    INTEGER,
    number   VARCHAR(10)
);

CREATE TABLE equipment (
    equipment_id   SERIAL PRIMARY KEY,
    room_id        INTEGER     NOT NULL,
    name           VARCHAR(100) NOT NULL,
    equipment_type VARCHAR(50)  NOT NULL,
    status         VARCHAR(20)  NOT NULL,
    purchase_date  DATE,
    serial_number  VARCHAR(100),
    CONSTRAINT fk_equipment_room
        FOREIGN KEY (room_id)
        REFERENCES room(room_id)
        ON DELETE RESTRICT
);

-- =====================
-- CLASSES & CLASS TYPE
-- =====================

CREATE TABLE class_type (
    class_name  VARCHAR(100) PRIMARY KEY,
    description TEXT NOT NULL
);

CREATE TABLE class (
    class_id   SERIAL PRIMARY KEY,
    class_name VARCHAR(100) NOT NULL,
    date       DATE         NOT NULL,
    start_time TIME         NOT NULL,
    end_time   TIME         NOT NULL,
    status     VARCHAR(20)  NOT NULL,
    trainer_id INTEGER      NOT NULL,
    room_id    INTEGER      NOT NULL,
    admin_id   INTEGER      NOT NULL,
    CONSTRAINT fk_class_type
        FOREIGN KEY (class_name)
        REFERENCES class_type(class_name)
        ON DELETE RESTRICT,
    CONSTRAINT fk_class_trainer
        FOREIGN KEY (trainer_id)
        REFERENCES trainer(trainer_id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_class_room
        FOREIGN KEY (room_id)
        REFERENCES room(room_id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_class_admin
        FOREIGN KEY (admin_id)
        REFERENCES admin_staff(admin_id)
        ON DELETE RESTRICT
);

-- ==================
-- HEALTH / METRICS
-- ==================

CREATE TABLE health_metric (
    metric_id          SERIAL PRIMARY KEY,
    member_id          INTEGER   NOT NULL,
    recorded_at        DATE      NOT NULL DEFAULT CURRENT_DATE,
    weight_kg          NUMERIC(5,2),
    body_fat_pct       NUMERIC(5,2),
    resting_heart_rate INTEGER,
    note               TEXT,
    CONSTRAINT fk_health_member
        FOREIGN KEY (member_id)
        REFERENCES member(member_id)
        ON DELETE CASCADE
);

CREATE TABLE trainer_availability (
    availability_id SERIAL PRIMARY KEY,
    trainer_id      INTEGER    NOT NULL,
    date            DATE       NOT NULL,
    start_time      TIME       NOT NULL,
    end_time        TIME       NOT NULL,
    note            TEXT,
    CONSTRAINT fk_availability_trainer
        FOREIGN KEY (trainer_id)
        REFERENCES trainer(trainer_id)
        ON DELETE CASCADE
);

-- =====================
-- RELATIONSHIP TABLES
-- =====================

-- Member–Class M:N with attributes (Takes)
CREATE TABLE takes (
    member_id         INTEGER    NOT NULL,
    class_id          INTEGER    NOT NULL,
    registration_date TIMESTAMP  NOT NULL DEFAULT NOW(),
    attendance_status VARCHAR(20),
    PRIMARY KEY (member_id, class_id),
    CONSTRAINT fk_takes_member
        FOREIGN KEY (member_id)
        REFERENCES member(member_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_takes_class
        FOREIGN KEY (class_id)
        REFERENCES class(class_id)
        ON DELETE CASCADE
);

-- Admin–Equipment M:N with attributes (Repair Requests)
CREATE TABLE requests_repair (
    request_id        SERIAL PRIMARY KEY,
    admin_id          INTEGER,
    equipment_id      INTEGER    NOT NULL,
    request_date      TIMESTAMP  NOT NULL DEFAULT NOW(),
    issue_description TEXT       NOT NULL,
    status            VARCHAR(20) NOT NULL,
    resolved_date     TIMESTAMP,
    CONSTRAINT fk_repair_admin
        FOREIGN KEY (admin_id)
        REFERENCES admin_staff(admin_id)
        ON DELETE SET NULL,
    CONSTRAINT fk_repair_equipment
        FOREIGN KEY (equipment_id)
        REFERENCES equipment(equipment_id)
        ON DELETE CASCADE
);

-- =========================================
-- INDEX: Speed up member lookup by last name
-- =========================================
CREATE INDEX idx_member_last_name
    ON member (last_name);

-- =========================================
-- VIEW: Class schedule with enrollment count
-- =========================================
CREATE OR REPLACE VIEW class_schedule_view AS
SELECT
    c.class_id,
    c.class_name,
    c.date,
    c.start_time,
    c.end_time,
    c.status,
    t.trainer_id,
    t.first_name AS trainer_first_name,
    t.last_name  AS trainer_last_name,
    r.room_id,
    r.name       AS room_name,
    COUNT(tk.member_id) AS enrolled_count
FROM class c
JOIN trainer t ON c.trainer_id = t.trainer_id
JOIN room   r  ON c.room_id    = r.room_id
LEFT JOIN takes tk ON tk.class_id = c.class_id
GROUP BY
    c.class_id,
    c.class_name,
    c.date,
    c.start_time,
    c.end_time,
    c.status,
    t.trainer_id,
    t.first_name,
    t.last_name,
    r.room_id,
    r.name;

-- =========================================
-- TRIGGER: Auto-set resolved_date when closing a repair
-- =========================================

-- 1) Trigger function
CREATE OR REPLACE FUNCTION set_resolved_date_when_closed()
RETURNS trigger AS $$
BEGIN
  -- If status changes TO 'Closed' and resolved_date is NULL, set it to today
  IF NEW.status = 'Closed'
     AND (OLD.status IS DISTINCT FROM 'Closed')
     AND NEW.resolved_date IS NULL THEN
    NEW.resolved_date := CURRENT_DATE;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 2) Trigger on requests_repair
CREATE TRIGGER trg_set_resolved_date_when_closed
BEFORE UPDATE OF status ON requests_repair
FOR EACH ROW
EXECUTE FUNCTION set_resolved_date_when_closed();

