from datetime import datetime, timezone
from typing import Annotated

from pydantic import BaseModel, ConfigDict, PlainSerializer


def dump_datetime(value: datetime | None) -> str | None:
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
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(APIModel):
    token: str


class ItemResponse(APIModel):
    id: int
    name: str
    price: float
    rating: float | None
    category_id: int


class ItemPageResponse(APIModel):
    items: list[ItemResponse]
    offset: int
    limit: int


class CategoryResponse(APIModel):
    id: int
    name: str


class CategoryPageResponse(APIModel):
    categories: list[CategoryResponse]
    offset: int
    limit: int


class ItemViewResponse(APIModel):
    id: int
    item_id: int
    user_id: int
    timestamp: UtcDateTime


class ItemViewPageResponse(APIModel):
    item_views: list[ItemViewResponse]
    offset: int
    limit: int


class OrderPartResponse(APIModel):
    id: int
    item_id: int
    order_id: int
    quantity: int


class OrderResponse(APIModel):
    id: int
    user_id: int
    placement_timestamp: OptionalUtcDateTime
    total_price: float


class OrderPageResponse(APIModel):
    orders: list[OrderResponse]
    offset: int
    limit: int


class OrderDetailsResponse(OrderResponse):
    order_parts: list[OrderPartResponse]


class CreatedOrderPartResponse(APIModel):
    order: OrderResponse
    order_part: OrderPartResponse


class OrderPartPageResponse(APIModel):
    order_parts: list[OrderPartResponse]
    offset: int
    limit: int


class FeedbackResponse(APIModel):
    id: int
    order_part_id: int
    user_id: int
    timestamp: UtcDateTime
    content: str
    rating: int


class FeedbackPageResponse(APIModel):
    feedbacks: list[FeedbackResponse]
    offset: int
    limit: int


class UserResponse(APIModel):
    id: int
    first_name: str
    last_name: str
    email: str | None
    login: str
    is_admin: bool


class UserPageResponse(APIModel):
    users: list[UserResponse]
    offset: int
    limit: int
