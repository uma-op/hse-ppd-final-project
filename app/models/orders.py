from pydantic import BaseModel, Field

from app.models.pagination import Pagination


class CreateOrderRequest(BaseModel):
    item_id: int
    cart_id: int
    amount: int = Field(gt=0)


class GetOrdersRequest(BaseModel):
    item_id: int | None = Field(default=None)
    cart_id: int | None = Field(default=None)

    pagination: Pagination


class GetOrderRequest(BaseModel):
    pass


class UpdateOrderRequest(BaseModel):
    item_id: int | None = Field(default=None)
    cart_id: int | None = Field(default=None)
    amount: int | None = Field(default=None, gt=0)


class DeleteOrderRequest(BaseModel):
    pass
