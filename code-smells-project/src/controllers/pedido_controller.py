"""Controller de Pedido — regras de criação de pedido e ciclo de status."""
from src.errors import NotFoundError, ValidationError
from src.models import pedido_model, produto_model

STATUS_VALIDOS = ("pendente", "aprovado", "enviado", "entregue", "cancelado")


class PedidoController:
    def __init__(self, notification_service):
        self.notifications = notification_service

    @staticmethod
    def _validar_itens(itens):
        if not isinstance(itens, list) or not itens:
            raise ValidationError("Pedido deve ter pelo menos 1 item")
        validados = []
        for item in itens:
            if not isinstance(item, dict):
                raise ValidationError("Item de pedido inválido")
            produto_id = item.get("produto_id")
            quantidade = item.get("quantidade")
            if not isinstance(produto_id, int) or not isinstance(quantidade, int) or quantidade <= 0:
                raise ValidationError("Item de pedido inválido: informe produto_id e quantidade positiva")
            validados.append({"produto_id": produto_id, "quantidade": quantidade})
        return validados

    def criar(self, dados):
        if not dados:
            raise ValidationError("Dados inválidos")
        usuario_id = dados.get("usuario_id")
        if not usuario_id:
            raise ValidationError("Usuario ID é obrigatório")
        itens = self._validar_itens(dados.get("itens", []))

        produtos = produto_model.buscar_por_ids({item["produto_id"] for item in itens})
        total = 0
        for item in itens:
            produto = produtos.get(item["produto_id"])
            if produto is None:
                raise ValidationError(f"Produto {item['produto_id']} não encontrado")
            if produto["estoque"] < item["quantidade"]:
                raise ValidationError(f"Estoque insuficiente para {produto['nome']}")
            item["preco_unitario"] = produto["preco"]
            total += produto["preco"] * item["quantidade"]
        total = round(total, 2)

        pedido_id = pedido_model.criar(usuario_id, itens, total)
        if pedido_id is None:  # estoque consumido por outra requisição entre a checagem e a baixa
            raise ValidationError("Estoque insuficiente para concluir o pedido")

        self.notifications.pedido_criado(pedido_id, usuario_id)
        return {"pedido_id": pedido_id, "total": total}

    def listar(self):
        return pedido_model.listar()

    def listar_por_usuario(self, usuario_id):
        return pedido_model.listar_por_usuario(usuario_id)

    def atualizar_status(self, pedido_id, dados):
        novo_status = (dados or {}).get("status", "")
        if novo_status not in STATUS_VALIDOS:
            raise ValidationError("Status inválido")
        if not pedido_model.existe(pedido_id):
            raise NotFoundError("Pedido não encontrado")

        pedido_model.atualizar_status(pedido_id, novo_status)

        if novo_status == "aprovado":
            self.notifications.pedido_aprovado(pedido_id)
        elif novo_status == "cancelado":
            self.notifications.pedido_cancelado(pedido_id)
