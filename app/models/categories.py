from pydantic import BaseModel, Field

from app.models.pagination import Pagination

CATEGORY_NAME_MAX_LENGTH = 32


class CreateCategoryRequest(BaseModel):
    """Создание категории товаров."""

    name: str = Field(min_length=1, max_length=CATEGORY_NAME_MAX_LENGTH)


class GetCategoriesRequest(BaseModel):
    """Фильтр списка категорий по подстроке имени."""

    name: str | None = Field(default=None, max_length=CATEGORY_NAME_MAX_LENGTH)

    pagination: Pagination


class UpdateCategoryRequest(BaseModel):
    """Частичное обновление категории."""

    name: str | None = Field(
        default=None, min_length=1, max_length=CATEGORY_NAME_MAX_LENGTH
    )
