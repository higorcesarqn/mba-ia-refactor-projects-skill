"""Validadores genéricos reutilizáveis (sem regra de negócio)."""
import re
from datetime import datetime

EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$")
COLOR_PATTERN = re.compile(r"^#[0-9a-fA-F]{6}$")
DATE_FORMAT = "%Y-%m-%d"


def is_valid_email(email):
    return isinstance(email, str) and EMAIL_PATTERN.match(email) is not None


def is_valid_color(color):
    return isinstance(color, str) and COLOR_PATTERN.match(color) is not None


def parse_date(value):
    """Converte 'YYYY-MM-DD' em datetime; retorna None se inválido."""
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except (TypeError, ValueError):
        return None


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)
