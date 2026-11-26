"""Controller de saúde da aplicação."""
from src.models import pedido_model, produto_model, usuario_model


def status(settings):
    return {
        "status": "ok",
        "database": "connected",
        "counts": {
            "produtos": produto_model.contar(),
            "usuarios": usuario_model.contar(),
            "pedidos": pedido_model.contar(),
        },
        "versao": settings["APP_VERSION"],
        "ambiente": settings["ENVIRONMENT"],
    }


def info(settings):
    return {
        "mensagem": f"Bem-vindo à {settings['APP_NAME']}",
        "versao": settings["APP_VERSION"],
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    }
