from pydantic import BaseModel, Field

from app.models.pagination import Pagination

ITEM_NAME_MAX_LENGTH = 256


class CreateItemRequest(BaseModel):
    """Создание товара. Рейтинг задаёт не администратор, а отзывы."""

    name: str = Field(min_length=1, max_length=ITEM_NAME_MAX_LENGTH)
    price: float = Field(gt=0)
    category_id: int


class PriceFilter(BaseModel):
    """Границы цены включительно. Любую из границ можно не передавать."""

    lower_bound: float | None = Field(ge=0, default=None)
    upper_bound: float | None = Field(gt=0, default=None)


class GetItemsRequest(BaseModel):
    """Фильтры каталога.

    Рейтинг задаёт минимальную среднюю оценку. Товары без отзывов не попадают.
    """

    name: str | None = Field(default=None, max_length=ITEM_NAME_MAX_LENGTH)
    category: int | None = Field(default=None)
    price: PriceFilter | None = Field(default=None)
    rating: float | None = Field(default=None, ge=1, le=5)

    pagination: Pagination


class UpdateItemRequest(BaseModel):
    """Частичное обновление товара: меняются только переданные поля."""

    name: str | None = Field(
        default=None, min_length=1, max_length=ITEM_NAME_MAX_LENGTH
    )
    price: float | None = Field(default=None, gt=0)
    category_id: int | None = Field(default=None)
