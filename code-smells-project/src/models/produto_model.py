"""Model de Produto — todo acesso a dados da tabela `produtos`."""
from src.database.connection import get_db

CAMPOS_PUBLICOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def _to_dict(row):
    return {campo: row[campo] for campo in CAMPOS_PUBLICOS}


def listar():
    rows = get_db().execute("SELECT * FROM produtos WHERE ativo = 1").fetchall()
    return [_to_dict(row) for row in rows]


def buscar_por_id(produto_id):
    row = get_db().execute("SELECT * FROM produtos WHERE id = ? AND ativo = 1", (produto_id,)).fetchone()
    return _to_dict(row) if row else None


def buscar_por_ids(produto_ids):
    if not produto_ids:
        return {}
    placeholders = ",".join("?" * len(produto_ids))
    rows = get_db().execute(
        f"SELECT * FROM produtos WHERE ativo = 1 AND id IN ({placeholders})", list(produto_ids)
    ).fetchall()
    return {row["id"]: _to_dict(row) for row in rows}


def pesquisar(termo=None, categoria=None, preco_min=None, preco_max=None):
    clausulas, params = ["ativo = 1"], []
    if termo:
        clausulas.append("(nome LIKE ? OR descricao LIKE ?)")
        params += [f"%{termo}%", f"%{termo}%"]
    if categoria:
        clausulas.append("categoria = ?")
        params.append(categoria)
    if preco_min is not None:
        clausulas.append("preco >= ?")
        params.append(preco_min)
    if preco_max is not None:
        clausulas.append("preco <= ?")
        params.append(preco_max)
    rows = get_db().execute(f"SELECT * FROM produtos WHERE {' AND '.join(clausulas)}", params).fetchall()
    return [_to_dict(row) for row in rows]


def inserir(nome, descricao, preco, estoque, categoria):
    db = get_db()
    with db:
        cursor = db.execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            (nome, descricao, preco, estoque, categoria),
        )
    return cursor.lastrowid


def atualizar(produto_id, nome, descricao, preco, estoque, categoria):
    db = get_db()
    with db:
        db.execute(
            "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        )


def desativar(produto_id):
    """Exclusão lógica: preserva o histórico de itens de pedido."""
    db = get_db()
    with db:
        db.execute("UPDATE produtos SET ativo = 0 WHERE id = ?", (produto_id,))


def baixar_estoque(db, produto_id, quantidade):
    """Decrementa o estoque de forma atômica. Retorna False se não houver saldo."""
    cursor = db.execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
        (quantidade, produto_id, quantidade),
    )
    return cursor.rowcount == 1


def contar():
    return get_db().execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
