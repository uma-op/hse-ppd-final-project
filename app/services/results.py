from dataclasses import dataclass
from typing import Generic, TypeVar

from app.schemas.order_parts import OrderPart
from app.schemas.orders import Order

T = TypeVar("T")


@dataclass
class Page(Generic[T]):
    """Страница списка: записи и запрошенные offset и limit."""

    items: list[T]
    offset: int
    limit: int


@dataclass
class OrderWithParts:
    """Заказ и его позиции для ответа с составом."""

    order: Order
    order_parts: list[OrderPart]


@dataclass
class CreatedOrderPart:
    """Созданная позиция и заказ, в который она попала."""

    order: Order
    order_part: OrderPart
