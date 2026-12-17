from fastapi import APIRouter, Depends, Response, status

from app.api.deps import CurrentUser, DbSession, get_current_user
from app.api.responses import UserPageResponse, UserResponse
from app.models.users import CreateUserRequest, GetUsersRequest, UpdateUserRequest
from app.services.users import UserService

router = APIRouter(
    prefix="/users", tags=["users"], dependencies=[Depends(get_current_user)]
)


@router.post(
    "/create", status_code=status.HTTP_201_CREATED, response_model=UserResponse
)
async def create_user(
    request: CreateUserRequest, session: DbSession, user: CurrentUser
) -> UserResponse:
    """Создаёт пользователя. Доступно только администратору."""
    return UserService(session).create(user, request)


@router.post("/get", response_model=UserPageResponse)
async def get_users(
    request: GetUsersRequest, session: DbSession, user: CurrentUser
) -> UserPageResponse:
    """Возвращает страницу пользователей. Доступно только администратору."""
    page = UserService(session).get_list(user, request)
    return UserPageResponse(users=page.items, offset=page.offset, limit=page.limit)


@router.get("/get/{id}", response_model=UserResponse)
async def get_user(id: int, session: DbSession, user: CurrentUser) -> UserResponse:
    """Возвращает пользователя по идентификатору. Доступно только администратору."""
    return UserService(session).get(user, id)


@router.post("/update/{id}", response_model=UserResponse)
async def update_user(
    id: int, request: UpdateUserRequest, session: DbSession, user: CurrentUser
) -> UserResponse:
    """Обновляет переданные поля пользователя. Доступно только администратору."""
    return UserService(session).update(user, id, request)


@router.delete("/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(id: int, session: DbSession, user: CurrentUser) -> Response:
    """Удаляет пользователя. Доступно только администратору."""
    UserService(session).delete(user, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
