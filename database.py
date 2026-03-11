"""SQLite database management for Personal Reality Dashboard."""

import sqlite3
from typing import Optional, List, Tuple
from contextlib import contextmanager


class DatabaseManager:
    """Manages SQLite database connection and schema."""

    def __init__(self, db_path: str = "dashboard.db"):
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        """Create tables if they do not exist."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    mood REAL NOT NULL,
                    sleep_hours REAL NOT NULL,
                    screen_time REAL NOT NULL,
                    study_hours REAL NOT NULL,
                    journal_text TEXT DEFAULT '',
                    UNIQUE(user_id, date),
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
                """
            )
            # Add journal_text column if it doesn't exist (for existing databases)
            try:
                cursor.execute("ALTER TABLE entries ADD COLUMN journal_text TEXT DEFAULT ''")
            except sqlite3.OperationalError:
                # Column already exists
                pass

    def execute(
        self,
        query: str,
        params: Optional[Tuple] = None,
        fetch_one: bool = False,
    ):
        """Execute a query and optionally return results."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            if fetch_one:
                return cursor.fetchone()
            return cursor.fetchall()

    def execute_insert(self, query: str, params: Tuple) -> int:
        """Execute INSERT and return last row id."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.lastrowid
