"""Model de Pedido — acesso às tabelas `pedidos` e `itens_pedido`."""
from src.database.connection import get_db
from src.models import produto_model

STATUS_INICIAL = "pendente"


class _EstoqueInsuficiente(Exception):
    pass


def criar(usuario_id, itens, total):
    """Cria pedido, itens e baixa de estoque em uma única transação.

    `itens`: lista de dicts com produto_id, quantidade e preco_unitario.
    Retorna o id do pedido ou None se algum item ficou sem estoque (rollback).
    """
    db = get_db()
    try:
        with db:
            cursor = db.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                (usuario_id, STATUS_INICIAL, total),
            )
            pedido_id = cursor.lastrowid
            for item in itens:
                if not produto_model.baixar_estoque(db, item["produto_id"], item["quantidade"]):
                    raise _EstoqueInsuficiente(item["produto_id"])
                db.execute(
                    "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                    (pedido_id, item["produto_id"], item["quantidade"], item["preco_unitario"]),
                )
        return pedido_id
    except _EstoqueInsuficiente:
        return None


def _com_itens(pedidos):
    """Anexa os itens a cada pedido com uma única query (sem N+1)."""
    if not pedidos:
        return []
    ids = [p["id"] for p in pedidos]
    placeholders = ",".join("?" * len(ids))
    rows = get_db().execute(
        f"""
        SELECT i.pedido_id, i.produto_id, i.quantidade, i.preco_unitario,
               COALESCE(p.nome, 'Desconhecido') AS produto_nome
          FROM itens_pedido i
          LEFT JOIN produtos p ON p.id = i.produto_id
         WHERE i.pedido_id IN ({placeholders})
         ORDER BY i.id
        """,
        ids,
    ).fetchall()

    por_pedido = {pid: [] for pid in ids}
    for row in rows:
        por_pedido[row["pedido_id"]].append({
            "produto_id": row["produto_id"],
            "produto_nome": row["produto_nome"],
            "quantidade": row["quantidade"],
            "preco_unitario": row["preco_unitario"],
        })

    return [
        {
            "id": p["id"],
            "usuario_id": p["usuario_id"],
            "status": p["status"],
            "total": p["total"],
            "criado_em": p["criado_em"],
            "itens": por_pedido[p["id"]],
        }
        for p in pedidos
    ]


def listar():
    return _com_itens(get_db().execute("SELECT * FROM pedidos").fetchall())


def listar_por_usuario(usuario_id):
    return _com_itens(get_db().execute("SELECT * FROM pedidos WHERE usuario_id = ?", (usuario_id,)).fetchall())


def existe(pedido_id):
    return get_db().execute("SELECT 1 FROM pedidos WHERE id = ?", (pedido_id,)).fetchone() is not None


def atualizar_status(pedido_id, novo_status):
    db = get_db()
    with db:
        db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))


def contar():
    return get_db().execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]


def resumo_vendas():
    """Totais agregados em uma única query."""
    row = get_db().execute(
        """
        SELECT COUNT(*)                                            AS total_pedidos,
               COALESCE(SUM(total), 0)                             AS faturamento,
               COALESCE(SUM(CASE WHEN status = 'pendente'  THEN 1 ELSE 0 END), 0) AS pendentes,
               COALESCE(SUM(CASE WHEN status = 'aprovado'  THEN 1 ELSE 0 END), 0) AS aprovados,
               COALESCE(SUM(CASE WHEN status = 'cancelado' THEN 1 ELSE 0 END), 0) AS cancelados
          FROM pedidos
        """
    ).fetchone()
    return dict(row)
