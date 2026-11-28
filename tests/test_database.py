
import sqlite3

import pytest

from database import connection as db
from database.seed import seed_database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    database_path = tmp_path / "test_tripwire.db"

    monkeypatch.setattr(
        db, "DATABASE_PATH", database_path
    )

    db.initialize_database()

    return database_path


def test_database_created(test_db):
    assert test_db.exists()


def test_all_tables_created(test_db):
    expected_tables = {
        "countries",
        "companies",
        "sources",
        "assets",
        "asset_operators",
        "asset_relationships",
        "observations",
    }

    with db.get_connection() as conn:
        rows = conn.execute("""
            SELECT name FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
        """).fetchall()

    actual_tables = {row["name"] for row in rows}

    assert actual_tables == expected_tables


def test_database_integrity(test_db):
    with db.get_connection() as conn:
        result = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

    assert result == "ok"


def test_foreign_keys_enabled(test_db):
    with db.get_connection() as conn:
        result = conn.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]

    assert result == 1


def test_invalid_country_reference(test_db):
    with pytest.raises(sqlite3.IntegrityError):
        with db.get_connection() as conn:
            conn.execute("""
                INSERT INTO assets
                    (name, asset_type, country_id)
                VALUES (?, ?, ?)
            """, ("Invalid asset", "mining", 999))


def test_seed_record_counts(test_db):
    seed_database()

    expected = {
        "countries": 1,
        "companies": 1,
        "sources": 3,
        "assets": 5,
        "asset_operators": 3,
        "asset_relationships": 4,
        "observations": 3,
    }

    with db.get_connection() as conn:
        for table, count in expected.items():
            actual = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            assert actual == count


def test_seed_idempotency(test_db):
    seed_database()

    tables = [
        "countries",
        "companies",
        "sources",
        "assets",
        "asset_operators",
        "asset_relationships",
        "observations",
    ]

    def get_counts():
        with db.get_connection() as conn:
            return {
                table: conn.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0]
                for table in tables
            }

    before = get_counts()

    seed_database()

    after = get_counts()

    assert before == after


def test_seed_foreign_key_integrity(test_db):
    seed_database()

    with db.get_connection() as conn:
        violations = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    assert len(violations) == 0


def test_invalid_coordinates(test_db):
    seed_database()

    with pytest.raises(sqlite3.IntegrityError):
        with db.get_connection() as conn:
            country_id = conn.execute(
                "SELECT id FROM countries LIMIT 1"
            ).fetchone()[0]

            conn.execute("""
                INSERT INTO assets
                    (name, asset_type, country_id,
                     latitude, longitude)
                VALUES (?, ?, ?, ?, ?)
            """, (
                "Invalid location",
                "mining",
                country_id,
                100,
                200,
            ))


def test_transaction_rollback(test_db):
    with pytest.raises(RuntimeError):
        with db.get_connection() as conn:
            conn.execute("""
                INSERT INTO countries (name)
                VALUES ('Rollback Test')
            """)

            raise RuntimeError("Simulated failure")

    with db.get_connection() as conn:
        result = conn.execute("""
            SELECT COUNT(*) FROM countries
            WHERE name = 'Rollback Test'
        """).fetchone()[0]

    assert result == 0
