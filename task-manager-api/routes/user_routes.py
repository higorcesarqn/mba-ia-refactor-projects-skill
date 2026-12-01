"""Views/Routes de Usuário e autenticação."""
from flask import Blueprint, jsonify, request

from middlewares.auth import bearer_token, has_admin_token


def build_user_blueprint(user_controller):
    user_bp = Blueprint("users", __name__)

    def current_requester():
        return user_controller.resolve_requester(bearer_token(), has_admin_token())

    @user_bp.get("/users")
    def get_users():
        return jsonify(user_controller.list_users_with_task_count()), 200

    @user_bp.get("/users/<int:user_id>")
    def get_user(user_id):
        user = user_controller.get_user(user_id)
        data = user.to_dict()
        data["tasks"] = [t.to_dict() for t in user_controller.get_user_tasks(user_id)]
        return jsonify(data), 200

    @user_bp.post("/users")
    def create_user():
        user = user_controller.create_user(request.get_json(silent=True), current_requester())
        return jsonify(user.to_dict()), 201

    @user_bp.put("/users/<int:user_id>")
    def update_user(user_id):
        user = user_controller.update_user(user_id, request.get_json(silent=True), current_requester())
        return jsonify(user.to_dict()), 200

    @user_bp.delete("/users/<int:user_id>")
    def delete_user(user_id):
        user_controller.delete_user(user_id, current_requester())
        return jsonify({"message": "Usuário deletado com sucesso"}), 200

    @user_bp.get("/users/<int:user_id>/tasks")
    def get_user_tasks(user_id):
        return jsonify([t.to_summary_dict() for t in user_controller.get_user_tasks(user_id)]), 200

    @user_bp.post("/login")
    def login():
        user, token = user_controller.login(request.get_json(silent=True))
        return jsonify({"message": "Login realizado com sucesso", "user": user.to_dict(), "token": token}), 200

    return user_bp
