"""Helpers de data/hora."""
from datetime import datetime, timezone


def utcnow():
    """Agora em UTC como datetime naive — compatível com as colunas DateTime (sem tz) do SQLite.

    Substitui `datetime.utcnow()`, deprecated desde o Python 3.12.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)
