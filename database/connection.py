
import sqlite3
from contextlib import contextmanager

from config import DATABASE_PATH, SCHEMA_PATH


@contextmanager
def get_connection():
    DATABASE_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    with get_connection() as connection:
        connection.executescript(schema)

    print("TRIPWIRE database initialized successfully.")
    print(f"Database location: {DATABASE_PATH}")


def verify_database():
    with get_connection() as connection:
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    print("\nDatabase tables:")

    for table in tables:
        print(f"  - {table['name']}")

    print(f"\nTotal tables: {len(tables)}")
    print(f"Integrity check: {integrity}")
    print(f"Foreign key violations: {len(violations)}")


if __name__ == "__main__":
    initialize_database()
    verify_database()
