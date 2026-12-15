from pydantic import BaseModel, Field

from app.models.pagination import Pagination

CATEGORY_NAME_MAX_LENGTH = 32


class CreateCategoryRequest(BaseModel):
    name: str = Field(min_length=1, max_length=CATEGORY_NAME_MAX_LENGTH)


class GetCategoriesRequest(BaseModel):
    name: str | None = Field(default=None, max_length=CATEGORY_NAME_MAX_LENGTH)

    pagination: Pagination


class GetCategoryRequest(BaseModel):
    pass


class UpdateCategoryRequest(BaseModel):
    id: int
    name: str | None = Field(
        default=None, min_length=1, max_length=CATEGORY_NAME_MAX_LENGTH
    )


class DeleteCategoryRequest(BaseModel):
    pass
