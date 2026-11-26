"""Configuração da aplicação — única fonte de valores sensíveis ou dependentes de ambiente."""
import os
import secrets


def _env_bool(name, default=False):
    return os.environ.get(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


class Settings:
    APP_NAME = "API da Loja"
    APP_VERSION = "1.0.0"
    ENVIRONMENT = os.environ.get("APP_ENV", "development")

    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = _env_bool("FLASK_DEBUG", False)

    # Sem SECRET_KEY no ambiente, gera uma chave efêmera (válida só para este processo).
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    SECRET_KEY_FROM_ENV = bool(os.environ.get("SECRET_KEY"))

    # Sem ADMIN_TOKEN no ambiente, os endpoints /admin/* ficam desabilitados (403).
    ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")

    DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
    CORS_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]

    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
