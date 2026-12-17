from pydantic import BaseModel, Field

from app.models.pagination import Pagination


class CreateOrderPartRequest(BaseModel):
    """Новая позиция корзины: товар и положительное количество."""

    item_id: int
    quantity: int = Field(gt=0)


class GetOrderPartsRequest(BaseModel):
    """Список позиций. Без order_id возвращаются позиции всех своих заказов."""

    order_id: int | None = Field(default=None)

    pagination: Pagination


class UpdateOrderPartRequest(BaseModel):
    """Новое количество позиции. Менять можно только позицию корзины."""

    quantity: int = Field(gt=0)
