import psycopg
import os
from contextlib import contextmanager
from typing import Generator

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "host=localhost dbname=userdb user=postgres password=postgres")

@contextmanager
def get_db_connection() -> Generator[psycopg.Connection, None, None]:
    """
    Context manager for database connections.
    Handles connection creation, transaction management, and cleanup.
    """
    conn = None
    try:
        conn = psycopg.connect(DATABASE_URL)
        yield conn
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            conn.close()

def test_connection():
    """Test database connection"""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                result = cur.fetchone()
                return result[0] == 1
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False