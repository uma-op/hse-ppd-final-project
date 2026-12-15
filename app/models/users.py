from pydantic import BaseModel, EmailStr, Field

from app.models.pagination import Pagination

USER_NAME_MAX_LENGTH = 256


class CreateUserRequest(BaseModel):
    first_name: str = Field(min_length=1, max_length=USER_NAME_MAX_LENGTH)
    last_name: str = Field(min_length=1, max_length=USER_NAME_MAX_LENGTH)
    email: EmailStr


class GetUsersRequest(BaseModel):
    first_name: str | None = Field(default=None, max_length=USER_NAME_MAX_LENGTH)
    last_name: str | None = Field(default=None, max_length=USER_NAME_MAX_LENGTH)
    email: str | None = Field(default=None)

    pagination: Pagination


class GetUserRequest(BaseModel):
    pass


class UpdateUserRequest(BaseModel):
    id: int
    first_name: str | None = Field(
        default=None, min_length=1, max_length=USER_NAME_MAX_LENGTH
    )
    last_name: str | None = Field(
        default=None, min_length=1, max_length=USER_NAME_MAX_LENGTH
    )
    email: EmailStr | None = Field(default=None)


class DeleteUserRequest(BaseModel):
    pass
