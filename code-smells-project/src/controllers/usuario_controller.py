"""Controller de Usuário — cadastro, consulta e autenticação."""
from werkzeug.security import check_password_hash, generate_password_hash

from src.errors import ConflictError, NotFoundError, UnauthorizedError, ValidationError
from src.models import usuario_model


def listar():
    return usuario_model.listar()


def buscar(usuario_id):
    usuario = usuario_model.buscar_por_id(usuario_id)
    if not usuario:
        raise NotFoundError("Usuário não encontrado")
    return usuario


def criar(dados):
    if not dados:
        raise ValidationError("Dados inválidos")
    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    if usuario_model.email_existe(email):
        raise ConflictError("Email já cadastrado")
    return usuario_model.inserir(nome, email, generate_password_hash(senha))


def autenticar(dados):
    dados = dados or {}
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")

    usuario, senha_hash = usuario_model.buscar_credenciais_por_email(email)
    if not usuario or not check_password_hash(senha_hash, senha):
        raise UnauthorizedError("Email ou senha inválidos")

    return {campo: usuario[campo] for campo in ("id", "nome", "email", "tipo")}
