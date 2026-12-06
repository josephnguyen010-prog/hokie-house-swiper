"""Shared test setup.

Tests drive the app through Flask's test client against a real MySQL test
database. Before every test the test database is rebuilt from db/schema.sql
and db/seed.sql, so each test starts from the same known data.
"""
import os
import pathlib

import pymysql
import pytest

TEST_DB = "hokie_house_swiper_test"

# Point the app at the test database before it is imported.
os.environ["DB_NAME"] = TEST_DB
os.environ.setdefault("DB_HOST", "127.0.0.1")

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _admin_connection(database=None):
    return pymysql.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "3309")),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", "change-me"),
        database=database,
        autocommit=True,
        client_flag=pymysql.constants.CLIENT.MULTI_STATEMENTS,
    )


def _run_sql_file(conn, name):
    """Run a file from db/, skipping its CREATE DATABASE and USE lines so it
    runs inside the test database instead of the real one."""
    lines = (ROOT / "db" / name).read_text(encoding="utf-8").splitlines()
    kept = [l for l in lines if not l.strip().upper().startswith(("CREATE DATABASE", "USE "))]
    with conn.cursor() as cur:
        cur.execute("\n".join(kept))
        while cur.nextset():
            pass


def rebuild_test_database():
    conn = _admin_connection()
    with conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {TEST_DB}")
    conn.close()
    conn = _admin_connection(TEST_DB)
    _run_sql_file(conn, "schema.sql")
    _run_sql_file(conn, "seed.sql")
    conn.close()


# The app connects when it is imported, so the database must exist first.
rebuild_test_database()

from app import app as flask_app  # noqa: E402


@pytest.fixture
def client():
    rebuild_test_database()
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c


@pytest.fixture
def db():
    """A separate connection for checking what the app saved."""
    conn = pymysql.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "3309")),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", "change-me"),
        database=TEST_DB,
        autocommit=True,
        cursorclass=pymysql.cursors.DictCursor,
    )

    def query(sql, args=None):
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()

    yield query
    conn.close()


def choose_student(client, student_id):
    """Make a Student the current Student for this test client's session."""
    with client.session_transaction() as sess:
        sess["student_id"] = student_id
