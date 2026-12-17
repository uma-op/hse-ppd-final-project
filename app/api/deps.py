from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.schemas.users import User
from app.services.auth import AuthService
from app.services.exceptions import UnauthorizedError

# auto_error=False: отсутствие заголовка обрабатываем сами и отдаём свой текст 401.
bearer_scheme = HTTPBearer(auto_error=False)

DbSession = Annotated[Session, Depends(get_session)]


def get_current_user(
    session: DbSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    """Возвращает пользователя по заголовку Authorization: Bearer."""
    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not credentials.credentials
    ):
        raise UnauthorizedError("Not authenticated")
    return AuthService(session).authenticate(credentials.credentials)


CurrentUser = Annotated[User, Depends(get_current_user)]
