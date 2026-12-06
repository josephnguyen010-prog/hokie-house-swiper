"""Small helpers around the app's single MySQL connection."""
from contextlib import contextmanager

import pymysql

from app import dbConn


def _ensure_connection():
    # MySQL drops connections that sit idle for hours; reopen it if so.
    try:
        dbConn.ping()
    except pymysql.err.Error:
        dbConn.connect()


def query(sql, args=None):
    """Run a SELECT and return every row as a dictionary."""
    _ensure_connection()
    with dbConn.cursor() as cur:
        cur.execute(sql, args)
        return cur.fetchall()


def query_one(sql, args=None):
    """Run a SELECT and return the first row, or None."""
    rows = query(sql, args)
    return rows[0] if rows else None


def execute(sql, args=None):
    """Run an INSERT, UPDATE or DELETE and return the new row's id, if any."""
    _ensure_connection()
    with dbConn.cursor() as cur:
        cur.execute(sql, args)
        return cur.lastrowid


@contextmanager
def transaction():
    """Group several statements so they all save or none do."""
    _ensure_connection()
    dbConn.begin()
    try:
        yield
        dbConn.commit()
    except Exception:
        dbConn.rollback()
        raise
