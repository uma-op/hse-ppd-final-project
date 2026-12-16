import secrets
import threading

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.auth import ChangePasswordRequest, LoginRequest
from app.schemas.users import User
from app.services.exceptions import UnauthorizedError
from app.services.passwords import hash_password, verify_password


class TokenStore:
    def __init__(self) -> None:
        self._by_token: dict[str, int] = {}
        self._by_user: dict[int, str] = {}
        self._lock = threading.Lock()

    def issue(self, user_id: int) -> str:
        with self._lock:
            return self._issue_locked(user_id)

    def refresh(self, token: str) -> str:
        with self._lock:
            user_id = self._by_token.get(token)
            if user_id is None:
                raise UnauthorizedError("Not authenticated")
            return self._issue_locked(user_id)

    def user_id(self, token: str) -> int:
        with self._lock:
            user_id = self._by_token.get(token)
        if user_id is None:
            raise UnauthorizedError("Not authenticated")
        return user_id

    def _issue_locked(self, user_id: int) -> str:
        previous = self._by_user.get(user_id)
        if previous is not None:
            self._by_token.pop(previous, None)
        token = secrets.token_urlsafe(32)
        self._by_token[token] = user_id
        self._by_user[user_id] = token
        return token


tokens = TokenStore()


class AuthService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def login(self, request: LoginRequest) -> str:
        user = self.session.scalar(select(User).where(User.login == request.login))
        if user is None or not verify_password(request.password, user.password_hash):
            raise UnauthorizedError("Invalid credentials")
        return tokens.issue(user.id)

    def refresh(self, token: str) -> str:
        user = self.authenticate(token)
        return tokens.issue(user.id)

    def authenticate(self, token: str) -> User:
        user = self.session.get(User, tokens.user_id(token))
        if user is None:
            raise UnauthorizedError("Not authenticated")
        return user

    def change_password(self, user: User, request: ChangePasswordRequest) -> None:
        if not verify_password(request.current_password, user.password_hash):
            raise UnauthorizedError("Invalid credentials")
        user.password_hash = hash_password(request.new_password)
        self.session.commit()
