"""Data models for Personal Reality Dashboard."""


class User:
    """Represents a user in the system."""

    def __init__(self, user_id: int, username: str, password_hash: str):
        self.id = user_id
        self.username = username
        self.password_hash = password_hash


class Entry:
    """Represents a daily entry."""

    def __init__(
        self,
        entry_id: int,
        user_id: int,
        date: str,
        mood: float,
        sleep_hours: float,
        screen_time: float,
        study_hours: float,
        journal_text: str = "",
    ):
        self.id = entry_id
        self.user_id = user_id
        self.date = date
        self.mood = mood
        self.sleep_hours = sleep_hours
        self.screen_time = screen_time
        self.study_hours = study_hours
        self.journal_text = journal_text

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "date": self.date,
            "mood": self.mood,
            "sleep_hours": self.sleep_hours,
            "screen_time": self.screen_time,
            "study_hours": self.study_hours,
            "journal_text": self.journal_text,
        }