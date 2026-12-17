from datetime import datetime, timezone
from typing import Annotated

from pydantic import BaseModel, ConfigDict, PlainSerializer


def dump_datetime(value: datetime | None) -> str | None:
    """Переводит время в UTC и сериализует его с суффиксом Z.

    Наивный datetime считается уже записанным в UTC.
    """
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    text = value.astimezone(timezone.utc).isoformat(timespec="seconds")
    if text.endswith("+00:00"):
        return text[:-6] + "Z"
    return text


UtcDateTime = Annotated[
    datetime,
    PlainSerializer(dump_datetime, return_type=str, when_used="json"),
]
OptionalUtcDateTime = UtcDateTime | None


class APIModel(BaseModel):
    """База ответов API: поля читаются из атрибутов ORM-объектов."""

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(APIModel):
    """Выданный токен авторизации."""

    token: str


class ItemResponse(APIModel):
    """Товар каталога. Рейтинг пуст, пока нет отзывов."""

    id: int
    name: str
    price: float
    rating: float | None
    category_id: int


class ItemPageResponse(APIModel):
    """Страница товаров."""

    items: list[ItemResponse]
    offset: int
    limit: int


class CategoryResponse(APIModel):
    """Категория товаров."""

    id: int
    name: str


class CategoryPageResponse(APIModel):
    """Страница категорий."""

    categories: list[CategoryResponse]
    offset: int
    limit: int


class ItemViewResponse(APIModel):
    """Одна запись истории просмотров."""

    id: int
    item_id: int
    user_id: int
    timestamp: UtcDateTime


class ItemViewPageResponse(APIModel):
    """Страница истории просмотров."""

    item_views: list[ItemViewResponse]
    offset: int
    limit: int


class OrderPartResponse(APIModel):
    """Позиция заказа."""

    id: int
    item_id: int
    order_id: int
    quantity: int


class OrderResponse(APIModel):
    """Заказ. Пустой placement_timestamp означает корзину."""

    id: int
    user_id: int
    placement_timestamp: OptionalUtcDateTime
    total_price: float


class OrderPageResponse(APIModel):
    """Страница заказов."""

    orders: list[OrderResponse]
    offset: int
    limit: int


class OrderDetailsResponse(OrderResponse):
    """Заказ вместе с позициями."""

    order_parts: list[OrderPartResponse]


class CreatedOrderPartResponse(APIModel):
    """Созданная позиция и заказ, в который она добавлена."""

    order: OrderResponse
    order_part: OrderPartResponse


class OrderPartPageResponse(APIModel):
    """Страница позиций заказа."""

    order_parts: list[OrderPartResponse]
    offset: int
    limit: int


class FeedbackResponse(APIModel):
    """Отзыв на позицию заказа."""

    id: int
    order_part_id: int
    user_id: int
    timestamp: UtcDateTime
    content: str
    rating: int


class FeedbackPageResponse(APIModel):
    """Страница отзывов."""

    feedbacks: list[FeedbackResponse]
    offset: int
    limit: int


class UserResponse(APIModel):
    """Пользователь. Пароль и его хеш в ответ не входят."""

    id: int
    first_name: str
    last_name: str
    email: str | None
    login: str
    is_admin: bool


class UserPageResponse(APIModel):
    """Страница пользователей."""

    users: list[UserResponse]
    offset: int
    limit: int
