"""Extração de credenciais da requisição. A decisão de autorização fica nos controllers."""
import hmac

from flask import current_app, request


def has_admin_token():
    """True se o header X-Admin-Token confere com o ADMIN_TOKEN do ambiente (vazio = desabilitado)."""
    expected = current_app.config.get("ADMIN_TOKEN", "")
    provided = request.headers.get("X-Admin-Token", "")
    return bool(expected) and hmac.compare_digest(provided, expected)


def bearer_token():
    """Token de `Authorization: Bearer <token>`, ou None se ausente."""
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    return token.strip() if scheme.lower() == "bearer" and token.strip() else None
