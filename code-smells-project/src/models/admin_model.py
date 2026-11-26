"""Operações administrativas de dados."""
from src.database.connection import get_db, get_read_only_db

TABELAS_EM_ORDEM_DE_DEPENDENCIA = ("itens_pedido", "pedidos", "produtos", "usuarios")


def limpar_tabelas():
    db = get_db()
    with db:
        for tabela in TABELAS_EM_ORDEM_DE_DEPENDENCIA:
            db.execute(f"DELETE FROM {tabela}")  # nomes vêm da constante acima, não do usuário


def consultar_somente_leitura(sql):
    """Executa uma única instrução em conexão read-only (escritas falham no SQLite)."""
    conn = get_read_only_db()
    try:
        return [dict(row) for row in conn.execute(sql).fetchall()]
    finally:
        conn.close()
