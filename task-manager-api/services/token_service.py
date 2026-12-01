"""Emissão e verificação de tokens de autenticação (assinados e com expiração)."""
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

TOKEN_SALT = "auth-token"


class TokenService:
    def __init__(self, secret_key, max_age_seconds):
        self._serializer = URLSafeTimedSerializer(secret_key, salt=TOKEN_SALT)
        self._max_age = max_age_seconds

    def issue(self, user_id):
        return self._serializer.dumps({"user_id": user_id})

    def user_id_from(self, token):
        """Retorna o user_id do token, ou None se a assinatura for inválida ou o token tiver expirado."""
        try:
            payload = self._serializer.loads(token, max_age=self._max_age)
        except (BadSignature, SignatureExpired):
            return None
        user_id = payload.get("user_id") if isinstance(payload, dict) else None
        return user_id if isinstance(user_id, int) else None
