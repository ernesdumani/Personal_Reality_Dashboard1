"""Authentication and user management."""

import hashlib
import sqlite3
import secrets
from typing import Optional
from models import User
from database import DatabaseManager


class UserManager:
    """Handles user registration, login, and password hashing."""

    def __init__(self, db: DatabaseManager):
        self.db = db
        self._salt_len = 32

    def _hash_password(self, password: str, salt: Optional[str] = None) -> tuple:
        """Hash password with salt. Returns (hash_hex, salt)."""
        if salt is None:
            salt = secrets.token_hex(self._salt_len)
        combined = (salt + password).encode("utf-8")
        h = hashlib.sha256(combined).hexdigest()
        return f"{salt}:{h}", salt

    def _verify_password(self, password: str, stored: str) -> bool:
        """Verify password against stored hash."""
        try:
            salt, _hash_part = stored.split(":", 1)
            new_hash, _ = self._hash_password(password, salt)
            return new_hash == stored
        except (ValueError, TypeError):
            return False

    def register(self, username: str, password: str) -> tuple[bool, str]:
        """
        Register a new user. Returns (success, message).
        """
        username = username.strip()
        if not username:
            return False, "Username cannot be empty."
        if not password or len(password) < 4:
            return False, "Password must be at least 4 characters."

        try:
            password_hash, _ = self._hash_password(password)
            self.db.execute_insert(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, password_hash),
            )
            return True, "Registration successful. You can log in now."
        except sqlite3.IntegrityError:
            return False, "Username already exists."
        except Exception as e:
            return False, f"Registration failed: {str(e)}"

    def login(self, username: str, password: str) -> Optional[User]:
        """Authenticate user and return User if valid, else None."""
        username = username.strip()
        if not username or not password:
            return None
        row = self.db.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (username,),
            fetch_one=True,
        )
        if row is None:
            return None
        if not self._verify_password(password, row["password_hash"]):
            return None
        return User(
            user_id=row["id"],
            username=row["username"],
            password_hash=row["password_hash"],
        )