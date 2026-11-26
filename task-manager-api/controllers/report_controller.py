"""Controller de Relatórios — estatísticas agregadas no banco."""
from collections import Counter
from datetime import timedelta

from sqlalchemy import case, func

from database import db
from errors import NotFoundError
from controllers.task_controller import completion_rate
from models.category import Category
from models.task import HIGH_PRIORITY_THRESHOLD, PRIORITY_LABELS, STATUS_DONE, VALID_STATUSES, Task
from models.user import User
from utils.time import utcnow

RECENT_ACTIVITY_DAYS = 7


def _count(stmt):
    return db.session.execute(stmt).scalar()


class ReportController:
    def summary(self):
        now = utcnow()
        since = now - timedelta(days=RECENT_ACTIVITY_DAYS)

        by_status = dict(db.session.execute(db.select(Task.status, func.count()).group_by(Task.status)).all())
        by_priority = dict(db.session.execute(db.select(Task.priority, func.count()).group_by(Task.priority)).all())

        overdue_tasks = db.session.execute(db.select(Task).where(Task.overdue_filter(now))).scalars().all()

        done_case = func.sum(case((Task.status == STATUS_DONE, 1), else_=0))
        per_user = {
            user_id: (total, done or 0)
            for user_id, total, done in db.session.execute(
                db.select(Task.user_id, func.count(), done_case).group_by(Task.user_id)
            ).all()
        }
        users = db.session.execute(db.select(User)).scalars().all()

        user_stats = []
        for user in users:
            total, completed = per_user.get(user.id, (0, 0))
            user_stats.append({
                "user_id": user.id,
                "user_name": user.name,
                "total_tasks": total,
                "completed_tasks": completed,
                "completion_rate": completion_rate(completed, total),
            })

        return {
            "generated_at": str(now),
            "overview": {
                "total_tasks": _count(db.select(func.count()).select_from(Task)),
                "total_users": _count(db.select(func.count()).select_from(User)),
                "total_categories": _count(db.select(func.count()).select_from(Category)),
            },
            "tasks_by_status": {status: by_status.get(status, 0) for status in VALID_STATUSES},
            "tasks_by_priority": {label: by_priority.get(p, 0) for p, label in PRIORITY_LABELS.items()},
            "overdue": {
                "count": len(overdue_tasks),
                "tasks": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "due_date": str(t.due_date),
                        "days_overdue": (now - t.due_date).days,
                    }
                    for t in overdue_tasks
                ],
            },
            "recent_activity": {
                "tasks_created_last_7_days": _count(
                    db.select(func.count()).select_from(Task).where(Task.created_at >= since)),
                "tasks_completed_last_7_days": _count(
                    db.select(func.count()).select_from(Task)
                    .where(Task.status == STATUS_DONE, Task.updated_at >= since)),
            },
            "user_productivity": user_stats,
        }

    def user_report(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado")

        tasks = db.session.execute(db.select(Task).filter_by(user_id=user_id)).scalars().all()
        by_status = Counter(t.status for t in tasks)
        total = len(tasks)

        return {
            "user": {"id": user.id, "name": user.name, "email": user.email},
            "statistics": {
                "total_tasks": total,
                **{status: by_status.get(status, 0) for status in ("done", "pending", "in_progress", "cancelled")},
                "overdue": sum(1 for t in tasks if t.is_overdue()),
                "high_priority": sum(1 for t in tasks if t.priority <= HIGH_PRIORITY_THRESHOLD),
                "completion_rate": completion_rate(by_status.get(STATUS_DONE, 0), total),
            },
        }
