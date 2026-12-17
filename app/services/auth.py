import secrets

from redis import Redis
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.auth import ChangePasswordRequest, LoginRequest
from app.redis_client import redis_client
from app.schemas.users import User
from app.services.exceptions import UnauthorizedError
from app.services.passwords import hash_password, verify_password

_TOKEN_PREFIX = "auth:token:"
# Один токен на пользователя. Скрипт атомарен, поэтому параллельный вход
# не оставляет два действующих ключа. EX задаёт срок жизни обеих записей.
_ISSUE_TOKEN = """
local user_key = KEYS[1]
local token_prefix = ARGV[1]
local user_id = ARGV[2]
local token = ARGV[3]
local ttl = tonumber(ARGV[4])
local previous = redis.call("GET", user_key)
if previous then
    redis.call("DEL", token_prefix .. previous)
end
redis.call("SET", token_prefix .. token, user_id, "EX", ttl)
redis.call("SET", user_key, token, "EX", ttl)
return token
"""


class TokenStore:
    """Хранит токены в Redis и удаляет их по истечении срока жизни."""

    def __init__(self, client: Redis, ttl_seconds: int) -> None:
        """Сохраняет клиент Redis и регистрирует скрипт выдачи токена."""
        self._client = client
        self._ttl = ttl_seconds
        self._issue = client.register_script(_ISSUE_TOKEN)

    def issue(self, user_id: int) -> str:
        """Выдаёт новый токен и сразу гасит предыдущий токен этого пользователя."""
        token = secrets.token_urlsafe(32)
        self._issue(
            keys=[self._user_key(user_id)],
            args=[_TOKEN_PREFIX, user_id, token, self._ttl],
        )
        return token

    def user_id(self, token: str) -> int:
        """Возвращает владельца токена.

        Протухший токен для Redis совпадает с отсутствующим: ключа уже нет.
        """
        user_id = self._client.get(self._token_key(token))
        if user_id is None:
            raise UnauthorizedError("Not authenticated")
        return int(user_id)

    @staticmethod
    def _token_key(token: str) -> str:
        """Ключ Redis, по которому токен находится пользователь."""
        return f"{_TOKEN_PREFIX}{token}"

    @staticmethod
    def _user_key(user_id: int) -> str:
        """Ключ Redis с единственным действующим токеном пользователя."""
        return f"auth:user:{user_id}"


tokens = TokenStore(redis_client, settings.token_ttl_seconds)


class AuthService:
    """Проверяет пароль и выдаёт токен. В базе лежит только хеш пароля."""

    def __init__(self, session: Session) -> None:
        """Сохраняет сессию для поиска пользователя."""
        self.session = session

    def login(self, request: LoginRequest) -> str:
        """Проверяет логин и пароль и возвращает новый токен.

        При входе сверяется только хеш. Сложность пароля проверяется,
        когда пароль задают заново.
        """
        user = self.session.scalar(select(User).where(User.login == request.login))
        if user is None or not verify_password(request.password, user.password_hash):
            raise UnauthorizedError("Invalid credentials")
        return tokens.issue(user.id)

    def refresh(self, token: str) -> str:
        """Меняет действующий токен на новый. Старый перестаёт приниматься."""
        user = self.authenticate(token)
        return tokens.issue(user.id)

    def authenticate(self, token: str) -> User:
        """Возвращает пользователя по токену.

        Удалённый пользователь не проходит, даже если ключ в Redis ещё жив.
        """
        user = self.session.get(User, tokens.user_id(token))
        if user is None:
            raise UnauthorizedError("Not authenticated")
        return user

    def change_password(self, user: User, request: ChangePasswordRequest) -> None:
        """Меняет пароль, если текущий пароль совпал с хешем."""
        if not verify_password(request.current_password, user.password_hash):
            raise UnauthorizedError("Invalid credentials")
        user.password_hash = hash_password(request.new_password)
        self.session.commit()
