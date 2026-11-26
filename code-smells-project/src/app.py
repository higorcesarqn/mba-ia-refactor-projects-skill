"""Composition root: monta configuração, banco, dependências, rotas e handlers."""
import logging

from flask import Flask
from flask_cors import CORS

from src.config.settings import Settings
from src.controllers.pedido_controller import PedidoController
from src.database.connection import close_db, get_db
from src.database.schema import init_db
from src.middlewares.error_handler import register_error_handlers
from src.services.notification_service import NotificationService
from src.views import admin_routes, health_routes, produto_routes, relatorio_routes, usuario_routes
from src.views.pedido_routes import build_pedido_blueprint


def create_app(settings=Settings):
    logging.basicConfig(level=settings.LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    app = Flask(__name__)
    app.config.from_object(settings)
    CORS(app, origins=settings.CORS_ORIGINS)

    if not settings.SECRET_KEY_FROM_ENV:
        app.logger.warning("SECRET_KEY não definida no ambiente; usando chave efêmera")
    if not settings.ADMIN_TOKEN:
        app.logger.warning("ADMIN_TOKEN não definido; endpoints /admin/* estão desabilitados")

    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db(get_db())

    pedido_controller = PedidoController(notification_service=NotificationService())

    app.register_blueprint(health_routes.bp)
    app.register_blueprint(produto_routes.bp)
    app.register_blueprint(usuario_routes.bp)
    app.register_blueprint(build_pedido_blueprint(pedido_controller))
    app.register_blueprint(relatorio_routes.bp)
    app.register_blueprint(admin_routes.bp)

    register_error_handlers(app)
    return app
