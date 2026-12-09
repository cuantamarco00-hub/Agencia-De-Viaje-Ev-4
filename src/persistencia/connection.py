import os
import sqlite3
from contextlib import contextmanager
from datetime import date

import pymysql
from dotenv import load_dotenv

# src/persistencia/connection.py -> project root is three levels up
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(ROOT, ".env"))


class DataIntegrityError(Exception):
    """A UNIQUE / FOREIGN KEY / CHECK constraint of the database was violated."""


def get_engine():
    """Return 'sqlite' or 'mysql' according to the .env file."""
    return os.getenv("DB_ENGINE", "sqlite").strip().lower()


def sql_marker():
    """SQLite uses ? and MySQL uses %s for query parameters."""
    return "?" if get_engine() == "sqlite" else "%s"


def lock_clause():
    """Row lock used inside transactions (SQLite locks the whole file instead)."""
    return "" if get_engine() == "sqlite" else " FOR UPDATE"


def today():
    return date.today().isoformat()


def open_connection():
    try:
        if get_engine() == "sqlite":
            path = os.path.join(ROOT, os.getenv("DB_SQLITE", "viajes_aventura.db"))
            conn = sqlite3.connect(path, timeout=10)
            conn.execute("PRAGMA foreign_keys = ON")  # enable foreign keys
            return conn
        return pymysql.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME"),
            charset="utf8mb4",
            connect_timeout=5,
        )
    except (sqlite3.Error, pymysql.MySQLError, OSError, ValueError) as error:
        raise ConnectionError(f"No se pudo conectar a la base de datos: {error}") from error


@contextmanager
def transaction():
    """One connection, one commit: everything inside succeeds or nothing is saved."""
    conn = open_connection()
    try:
        if get_engine() == "sqlite":
            conn.execute("BEGIN IMMEDIATE")  # serialize writers (seat control)
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
