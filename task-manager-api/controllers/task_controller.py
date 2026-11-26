"""Controller de Task — validação e fluxo dos casos de uso de tarefas."""
import logging

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from database import db
from errors import NotFoundError, ValidationError
from models.category import Category
from models.task import (
    DEFAULT_PRIORITY, MAX_PRIORITY, MAX_TITLE_LENGTH, MIN_PRIORITY, MIN_TITLE_LENGTH,
    STATUS_DONE, STATUS_PENDING, VALID_STATUSES, Task,
)
from models.user import User
from utils.time import utcnow
from utils.validators import is_int, parse_date

logger = logging.getLogger(__name__)


def completion_rate(done, total):
    return round((done / total) * 100, 2) if total > 0 else 0


def _parse_int_param(value, error_message):
    if value in (None, ""):
        return None
    try:
        return int(value)
    except ValueError:
        raise ValidationError(error_message)


class TaskController:
    def __init__(self, notification_service):
        self.notifications = notification_service

    # ---------- validação ----------
    @staticmethod
    def _validate_title(title):
        if not isinstance(title, str):
            raise ValidationError("Título inválido")
        if len(title) < MIN_TITLE_LENGTH:
            raise ValidationError("Título muito curto")
        if len(title) > MAX_TITLE_LENGTH:
            raise ValidationError("Título muito longo")
        return title

    @staticmethod
    def _validate_fields(data, task):
        """Aplica em `task` os campos presentes em `data`, validando cada um."""
        if "title" in data:
            task.title = TaskController._validate_title(data["title"])
        if "description" in data:
            task.description = data["description"]
        if "status" in data:
            if data["status"] not in VALID_STATUSES:
                raise ValidationError("Status inválido")
            task.status = data["status"]
        if "priority" in data:
            priority = data["priority"]
            if not is_int(priority) or not MIN_PRIORITY <= priority <= MAX_PRIORITY:
                raise ValidationError(f"Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}")
            task.priority = priority
        if "user_id" in data:
            if data["user_id"] and not db.session.get(User, data["user_id"]):
                raise NotFoundError("Usuário não encontrado")
            task.user_id = data["user_id"]
        if "category_id" in data:
            if data["category_id"] and not db.session.get(Category, data["category_id"]):
                raise NotFoundError("Categoria não encontrada")
            task.category_id = data["category_id"]
        if "due_date" in data:
            if data["due_date"]:
                parsed = parse_date(data["due_date"])
                if not parsed:
                    raise ValidationError("Formato de data inválido. Use YYYY-MM-DD")
                task.due_date = parsed
            else:
                task.due_date = None
        if "tags" in data and data["tags"] is not None:
            task.set_tags(data["tags"])

    # ---------- consultas ----------
    def list_tasks(self):
        stmt = db.select(Task).options(joinedload(Task.user), joinedload(Task.category))
        return db.session.execute(stmt).scalars().all()

    def get_task(self, task_id):
        task = db.session.get(Task, task_id)
        if not task:
            raise NotFoundError("Task não encontrada")
        return task

    def search(self, query, status, priority, user_id):
        stmt = db.select(Task)
        if query:
            stmt = stmt.where(db.or_(Task.title.like(f"%{query}%"), Task.description.like(f"%{query}%")))
        if status:
            stmt = stmt.where(Task.status == status)
        priority = _parse_int_param(priority, "Prioridade inválida")
        if priority is not None:
            stmt = stmt.where(Task.priority == priority)
        user_id = _parse_int_param(user_id, "user_id inválido")
        if user_id is not None:
            stmt = stmt.where(Task.user_id == user_id)
        return db.session.execute(stmt).scalars().all()

    def stats(self):
        by_status = dict(db.session.execute(db.select(Task.status, func.count()).group_by(Task.status)).all())
        total = sum(by_status.values())
        overdue = db.session.execute(db.select(func.count()).select_from(Task).where(Task.overdue_filter())).scalar()
        done = by_status.get(STATUS_DONE, 0)
        return {
            "total": total,
            **{status: by_status.get(status, 0) for status in VALID_STATUSES},
            "overdue": overdue,
            "completion_rate": completion_rate(done, total),
        }

    # ---------- comandos ----------
    def create_task(self, data):
        if not data:
            raise ValidationError("Dados inválidos")
        if not data.get("title"):
            raise ValidationError("Título é obrigatório")

        task = Task(status=STATUS_PENDING, priority=DEFAULT_PRIORITY, description="")
        self._validate_fields(data, task)

        db.session.add(task)
        db.session.commit()
        logger.info("Task criada: %s - %s", task.id, task.title)

        if task.user:
            self.notifications.notify_task_assigned(task.user, task)
        return task

    def update_task(self, task_id, data):
        task = self.get_task(task_id)
        if not data:
            raise ValidationError("Dados inválidos")

        self._validate_fields(data, task)
        task.updated_at = utcnow()
        db.session.commit()
        logger.info("Task atualizada: %s", task.id)
        return task

    def delete_task(self, task_id):
        task = self.get_task(task_id)
        db.session.delete(task)
        db.session.commit()
        logger.info("Task deletada: %s", task_id)
