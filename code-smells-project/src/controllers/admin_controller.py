"""Controller administrativo — reset de dados e consultas somente leitura."""
import logging
import sqlite3

from src.errors import ValidationError
from src.models import admin_model

logger = logging.getLogger(__name__)


def resetar_banco():
    admin_model.limpar_tabelas()
    logger.warning("Banco de dados resetado via endpoint administrativo")


def consultar(dados):
    sql = ((dados or {}).get("sql") or "").strip()
    if not sql:
        raise ValidationError("Query não informada")
    if not sql.upper().startswith("SELECT"):
        raise ValidationError("Apenas consultas SELECT são permitidas")
    try:
        return admin_model.consultar_somente_leitura(sql)
    except sqlite3.Error as exc:
        raise ValidationError(f"Consulta inválida: {exc}")
