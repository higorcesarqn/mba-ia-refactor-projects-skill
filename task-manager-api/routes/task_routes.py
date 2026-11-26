"""Views/Routes de Task — mapeamento HTTP → TaskController."""
from flask import Blueprint, jsonify, request


def build_task_blueprint(task_controller):
    task_bp = Blueprint("tasks", __name__)

    @task_bp.get("/tasks")
    def get_tasks():
        tasks = task_controller.list_tasks()
        return jsonify([t.to_dict(include_overdue=True, include_names=True) for t in tasks]), 200

    @task_bp.get("/tasks/<int:task_id>")
    def get_task(task_id):
        return jsonify(task_controller.get_task(task_id).to_dict(include_overdue=True)), 200

    @task_bp.post("/tasks")
    def create_task():
        task = task_controller.create_task(request.get_json(silent=True))
        return jsonify(task.to_dict()), 201

    @task_bp.put("/tasks/<int:task_id>")
    def update_task(task_id):
        task = task_controller.update_task(task_id, request.get_json(silent=True))
        return jsonify(task.to_dict()), 200

    @task_bp.delete("/tasks/<int:task_id>")
    def delete_task(task_id):
        task_controller.delete_task(task_id)
        return jsonify({"message": "Task deletada com sucesso"}), 200

    @task_bp.get("/tasks/search")
    def search_tasks():
        tasks = task_controller.search(
            query=request.args.get("q", ""),
            status=request.args.get("status", ""),
            priority=request.args.get("priority", ""),
            user_id=request.args.get("user_id", ""),
        )
        return jsonify([t.to_dict() for t in tasks]), 200

    @task_bp.get("/tasks/stats")
    def task_stats():
        return jsonify(task_controller.stats()), 200

    return task_bp
