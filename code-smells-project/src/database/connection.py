"""Conexão SQLite por requisição (sem estado global mutável)."""
import sqlite3

from flask import current_app, g


def _connect(path, read_only=False):
    if read_only:
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    else:
        conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    if "db" not in g:
        g.db = _connect(current_app.config["DATABASE_PATH"])
    return g.db


def get_read_only_db():
    """Conexão somente leitura, usada pela consulta administrativa."""
    return _connect(current_app.config["DATABASE_PATH"], read_only=True)


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()
