"""Controller de Categoria."""
from sqlalchemy import func

from database import db
from errors import NotFoundError, ValidationError
from models.category import DEFAULT_COLOR, Category
from models.task import Task
from utils.validators import is_valid_color


def _validate_color(color):
    if not is_valid_color(color):
        raise ValidationError("Cor inválida. Use o formato #RRGGBB")
    return color


class CategoryController:
    def list_with_task_count(self):
        counts = dict(db.session.execute(
            db.select(Task.category_id, func.count()).group_by(Task.category_id)
        ).all())
        categories = db.session.execute(db.select(Category)).scalars().all()
        return [{**c.to_dict(), "task_count": counts.get(c.id, 0)} for c in categories]

    def get(self, category_id):
        category = db.session.get(Category, category_id)
        if not category:
            raise NotFoundError("Categoria não encontrada")
        return category

    def create(self, data):
        if not data:
            raise ValidationError("Dados inválidos")
        if not data.get("name"):
            raise ValidationError("Nome é obrigatório")

        category = Category(
            name=data["name"],
            description=data.get("description", ""),
            color=_validate_color(data.get("color", DEFAULT_COLOR)),
        )
        db.session.add(category)
        db.session.commit()
        return category

    def update(self, category_id, data):
        category = self.get(category_id)
        if not data:
            raise ValidationError("Dados inválidos")
        if "name" in data:
            category.name = data["name"]
        if "description" in data:
            category.description = data["description"]
        if "color" in data:
            category.color = _validate_color(data["color"])
        db.session.commit()
        return category

    def delete(self, category_id):
        """Remove a categoria e desvincula as tasks na mesma transação (sem órfãos)."""
        category = self.get(category_id)
        db.session.execute(db.update(Task).where(Task.category_id == category_id).values(category_id=None))
        db.session.delete(category)
        db.session.commit()
