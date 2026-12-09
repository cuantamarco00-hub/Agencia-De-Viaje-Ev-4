import sqlite3

import pymysql

from persistencia.connection import DataIntegrityError, open_connection, sql_marker

INTEGRITY_ERRORS = (sqlite3.IntegrityError, pymysql.IntegrityError)


def to_text(value):
    """Dates come back as date objects from MySQL and as text from SQLite."""
    return None if value is None else str(value)


class BaseDAO:
    """Runs parameterized SQL. Write queries with ? (changed to the engine marker).

    If `conn` is given, the caller owns the transaction (no commit/close here).
    """

    @staticmethod
    def write(sql, params=(), conn=None):
        """INSERT / UPDATE / DELETE. Returns (last_id, affected_rows)."""
        own = conn is None
        if own:
            conn = open_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(sql.replace("?", sql_marker()), params)
            if own:
                conn.commit()
            return cursor.lastrowid, cursor.rowcount
        except INTEGRITY_ERRORS as error:
            if own:
                conn.rollback()
            raise DataIntegrityError(str(error)) from error
        except Exception:
            if own:
                conn.rollback()
            raise
        finally:
            if own:
                conn.close()

    @staticmethod
    def read(sql, params=(), conn=None):
        """SELECT. Returns all rows."""
        own = conn is None
        if own:
            conn = open_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(sql.replace("?", sql_marker()), params)
            return cursor.fetchall()
        finally:
            if own:
                conn.close()
