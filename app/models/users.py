from pydantic import BaseModel, EmailStr, Field

from app.models.auth import LOGIN_MAX_LENGTH, Password
from app.models.pagination import Pagination

USER_NAME_MAX_LENGTH = 256


class CreateUserRequest(BaseModel):
    """Создание пользователя администратором. Пароль проходит проверку сложности."""

    first_name: str = Field(min_length=1, max_length=USER_NAME_MAX_LENGTH)
    last_name: str = Field(min_length=1, max_length=USER_NAME_MAX_LENGTH)
    login: str = Field(min_length=1, max_length=LOGIN_MAX_LENGTH)
    password: Password
    is_admin: bool
    email: EmailStr | None = None


class GetUsersRequest(BaseModel):
    """Фильтры списка пользователей. Почта ищется как подстрока, не как адрес."""

    first_name: str | None = Field(default=None, max_length=USER_NAME_MAX_LENGTH)
    last_name: str | None = Field(default=None, max_length=USER_NAME_MAX_LENGTH)
    email: str | None = Field(default=None)
    login: str | None = Field(default=None, max_length=LOGIN_MAX_LENGTH)

    pagination: Pagination


class UpdateUserRequest(BaseModel):
    """Частичное обновление пользователя. Пустая почта в теле очищает поле."""

    first_name: str | None = Field(
        default=None, min_length=1, max_length=USER_NAME_MAX_LENGTH
    )
    last_name: str | None = Field(
        default=None, min_length=1, max_length=USER_NAME_MAX_LENGTH
    )
    login: str | None = Field(default=None, min_length=1, max_length=LOGIN_MAX_LENGTH)
    password: Password | None = None
    is_admin: bool | None = None
    email: EmailStr | None = None
