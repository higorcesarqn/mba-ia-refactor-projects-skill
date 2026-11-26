"""Controller de Usuário — cadastro, consulta, autenticação e permissões."""
import logging

from itsdangerous import URLSafeTimedSerializer
from sqlalchemy import func

from database import db
from errors import ConflictError, ForbiddenError, NotFoundError, UnauthorizedError, ValidationError
from models.task import Task
from models.user import MIN_PASSWORD_LENGTH, ROLE_USER, VALID_ROLES, User
from utils.validators import is_valid_email

logger = logging.getLogger(__name__)

TOKEN_SALT = "auth-token"


class UserController:
    def __init__(self, secret_key):
        self.serializer = URLSafeTimedSerializer(secret_key, salt=TOKEN_SALT)

    # ---------- validação ----------
    @staticmethod
    def _validate_email_unique(email, current_user_id=None):
        if not is_valid_email(email):
            raise ValidationError("Email inválido")
        existing = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()
        if existing and existing.id != current_user_id:
            raise ConflictError("Email já cadastrado")

    @staticmethod
    def _validate_role(role, is_admin_request):
        if role not in VALID_ROLES:
            raise ValidationError("Role inválido")
        if role != ROLE_USER and not is_admin_request:
            raise ForbiddenError("Apenas administradores podem atribuir este papel")

    # ---------- consultas ----------
    def list_users_with_task_count(self):
        counts = dict(db.session.execute(
            db.select(Task.user_id, func.count()).where(Task.user_id.isnot(None)).group_by(Task.user_id)
        ).all())
        users = db.session.execute(db.select(User)).scalars().all()
        return [{**u.to_dict(), "task_count": counts.get(u.id, 0)} for u in users]

    def get_user(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado")
        return user

    def get_user_tasks(self, user_id):
        self.get_user(user_id)
        return db.session.execute(db.select(Task).filter_by(user_id=user_id)).scalars().all()

    # ---------- comandos ----------
    def create_user(self, data, is_admin_request=False):
        if not data:
            raise ValidationError("Dados inválidos")
        name, email, password = data.get("name"), data.get("email"), data.get("password")
        role = data.get("role", ROLE_USER)

        if not name:
            raise ValidationError("Nome é obrigatório")
        if not email:
            raise ValidationError("Email é obrigatório")
        if not password:
            raise ValidationError("Senha é obrigatória")
        if not is_valid_email(email):
            raise ValidationError("Email inválido")
        if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
            raise ValidationError(f"Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres")
        self._validate_email_unique(email)
        self._validate_role(role, is_admin_request)

        user = User(name=name, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        logger.info("Usuário criado: %s", user.id)
        return user

    def update_user(self, user_id, data, is_admin_request=False):
        user = self.get_user(user_id)
        if not data:
            raise ValidationError("Dados inválidos")

        if "name" in data:
            user.name = data["name"]
        if "email" in data:
            self._validate_email_unique(data["email"], current_user_id=user_id)
            user.email = data["email"]
        if "password" in data:
            if not isinstance(data["password"], str) or len(data["password"]) < MIN_PASSWORD_LENGTH:
                raise ValidationError("Senha muito curta")
            user.set_password(data["password"])
        if "role" in data:
            self._validate_role(data["role"], is_admin_request)
            user.role = data["role"]
        if "active" in data:
            user.active = bool(data["active"])

        db.session.commit()
        return user

    def delete_user(self, user_id):
        user = self.get_user(user_id)
        db.session.execute(db.delete(Task).where(Task.user_id == user_id))
        db.session.delete(user)
        db.session.commit()
        logger.info("Usuário deletado: %s", user_id)

    def login(self, data):
        if not data:
            raise ValidationError("Dados inválidos")
        email, password = data.get("email"), data.get("password")
        if not email or not password:
            raise ValidationError("Email e senha são obrigatórios")

        user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()
        if not user or not user.check_password(password):
            raise UnauthorizedError("Credenciais inválidas")
        if not user.active:
            raise ForbiddenError("Usuário inativo")

        token = self.serializer.dumps({"user_id": user.id})
        return user, token
