# app/db.py
import os
from contextlib import contextmanager

from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is not set. Put it in a .env file, e.g.\n"
        "DATABASE_URL=postgresql://user:password@localhost:5432/fitness_club"
    )


def get_connection():
    """
    Returns a new psycopg2 connection using DATABASE_URL.
    Caller is responsible for closing it, or use get_cursor() context manager.
    """
    return psycopg2.connect(DATABASE_URL)


@contextmanager
def get_cursor(dict_results: bool = False):
    """
    Context manager that yields a cursor and handles commit/rollback.

    Usage:
        from app.db import get_cursor

        with get_cursor() as cur:
            cur.execute("SELECT * FROM member")
            rows = cur.fetchall()

    If dict_results=True, rows will be dict-like (RealDictCursor).
    """
    conn = None
    cur = None
    try:
        conn = get_connection()
        cursor_factory = RealDictCursor if dict_results else None
        cur = conn.cursor(cursor_factory=cursor_factory)
        yield cur
        conn.commit()
    except Exception:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def test_connection():
    """
    Quick check that the DB is reachable.
    """
    try:
        with get_cursor() as cur:
            cur.execute("SELECT 1;")
            print("Database connection OK")
    except Exception as e:
        print("Database connection failed:")
        print(e)
