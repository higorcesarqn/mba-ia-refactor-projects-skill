"""Views/Routes de Categoria (antes misturadas em report_routes.py)."""
from flask import Blueprint, jsonify, request


def build_category_blueprint(category_controller):
    category_bp = Blueprint("categories", __name__)

    @category_bp.get("/categories")
    def get_categories():
        return jsonify(category_controller.list_with_task_count()), 200

    @category_bp.post("/categories")
    def create_category():
        return jsonify(category_controller.create(request.get_json(silent=True)).to_dict()), 201

    @category_bp.put("/categories/<int:cat_id>")
    def update_category(cat_id):
        return jsonify(category_controller.update(cat_id, request.get_json(silent=True)).to_dict()), 200

    @category_bp.delete("/categories/<int:cat_id>")
    def delete_category(cat_id):
        category_controller.delete(cat_id)
        return jsonify({"message": "Categoria deletada"}), 200

    return category_bp
