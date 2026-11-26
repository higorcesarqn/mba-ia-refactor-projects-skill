"""Verificação do token administrativo (header X-Admin-Token)."""
import hmac

from flask import current_app, request


def is_admin_request():
    expected = current_app.config.get("ADMIN_TOKEN", "")
    provided = request.headers.get("X-Admin-Token", "")
    return bool(expected) and hmac.compare_digest(provided, expected)
