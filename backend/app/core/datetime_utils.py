from datetime import datetime, timezone


def ensure_utc(dt: datetime) -> datetime:
    """Normalize a datetime to timezone-aware UTC for safe SQLite comparisons."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def utc_now() -> datetime:
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)
