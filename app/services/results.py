from dataclasses import dataclass
from typing import Generic, TypeVar

from app.schemas.order_parts import OrderPart
from app.schemas.orders import Order

T = TypeVar("T")


@dataclass
class Page(Generic[T]):
    items: list[T]
    offset: int
    limit: int


@dataclass
class OrderWithParts:
    order: Order
    order_parts: list[OrderPart]


@dataclass
class CreatedOrderPart:
    order: Order
    order_part: OrderPart
