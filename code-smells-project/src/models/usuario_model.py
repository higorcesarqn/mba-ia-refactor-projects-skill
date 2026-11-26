"""Model de Usuário — acesso à tabela `usuarios`. Nunca expõe o hash da senha."""
from src.database.connection import get_db

CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")
TIPO_PADRAO = "cliente"


def _to_dict(row):
    return {campo: row[campo] for campo in CAMPOS_PUBLICOS}


def listar():
    rows = get_db().execute("SELECT * FROM usuarios").fetchall()
    return [_to_dict(row) for row in rows]


def buscar_por_id(usuario_id):
    row = get_db().execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return _to_dict(row) if row else None


def buscar_credenciais_por_email(email):
    """Retorna (usuario_publico, hash_da_senha) ou (None, None)."""
    row = get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    if not row:
        return None, None
    return _to_dict(row), row["senha"]


def email_existe(email):
    return get_db().execute("SELECT 1 FROM usuarios WHERE email = ?", (email,)).fetchone() is not None


def inserir(nome, email, senha_hash, tipo=TIPO_PADRAO):
    db = get_db()
    with db:
        cursor = db.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, tipo),
        )
    return cursor.lastrowid


def contar():
    return get_db().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
