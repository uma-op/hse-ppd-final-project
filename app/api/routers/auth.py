from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from fastapi.security import HTTPAuthorizationCredentials

from app.api.deps import CurrentUser, DbSession, bearer_scheme
from app.api.responses import TokenResponse, UserResponse
from app.models.auth import ChangePasswordRequest, LoginRequest, RegisterRequest
from app.services.auth import AuthService
from app.services.exceptions import UnauthorizedError
from app.services.users import UserService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse
)
async def register(request: RegisterRequest, session: DbSession) -> UserResponse:
    """Создаёт покупателя без токена. Права администратора не выдаются."""
    return UserService(session).register(request)


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, session: DbSession) -> TokenResponse:
    """Возвращает токен по логину и паролю. Токен для этого метода не нужен."""
    token = AuthService(session).login(request)
    return TokenResponse(token=token)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    session: DbSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> TokenResponse:
    """Заменяет переданный токен новым.

    Роутер авторизации не требует токен на всех методах, поэтому заголовок
    проверяется здесь, а не общей зависимостью.
    """
    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not credentials.credentials
    ):
        raise UnauthorizedError("Not authenticated")
    token = AuthService(session).refresh(credentials.credentials)
    return TokenResponse(token=token)


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    request: ChangePasswordRequest, user: CurrentUser, session: DbSession
) -> Response:
    """Меняет пароль текущего пользователя. Тело ответа пустое."""
    AuthService(session).change_password(user, request)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
