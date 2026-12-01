"""Composition root e entry point: python app.py"""
import logging
from datetime import datetime

from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from controllers.category_controller import CategoryController
from controllers.report_controller import ReportController
from controllers.task_controller import TaskController
from controllers.user_controller import UserController
from database import db
from middlewares.error_handler import register_error_handlers
from routes.category_routes import build_category_blueprint
from routes.report_routes import build_report_blueprint
from routes.task_routes import build_task_blueprint
from routes.user_routes import build_user_blueprint
from services.notification_service import NotificationService
from services.token_service import TokenService


def create_app(settings=Settings):
    logging.basicConfig(level=settings.LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    app = Flask(__name__)
    app.config.from_object(settings)
    CORS(app, origins=settings.CORS_ORIGINS)
    db.init_app(app)

    if not settings.SECRET_KEY_FROM_ENV:
        app.logger.warning("SECRET_KEY não definida no ambiente; tokens valerão só até o restart")

    notification_service = NotificationService.from_config(app.config)
    token_service = TokenService(settings.SECRET_KEY, settings.TOKEN_MAX_AGE_SECONDS)

    app.register_blueprint(build_task_blueprint(TaskController(notification_service)))
    app.register_blueprint(build_user_blueprint(UserController(token_service)))
    app.register_blueprint(build_report_blueprint(ReportController()))
    app.register_blueprint(build_category_blueprint(CategoryController()))

    @app.get("/health")
    def health():
        return {"status": "ok", "timestamp": str(datetime.now())}

    @app.get("/")
    def index():
        return {"message": settings.APP_NAME, "version": settings.APP_VERSION}

    register_error_handlers(app)

    with app.app_context():
        import models  # noqa: F401  (registra as tabelas)
        db.create_all()

    return app


if __name__ == "__main__":
    create_app().run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
