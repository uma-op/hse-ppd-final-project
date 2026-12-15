from pydantic import BaseModel, Field

from app.models.pagination import Pagination


class CreateOrderPartRequest(BaseModel):
    item_id: int
    quantity: int = Field(gt=0)


class GetOrderPartsRequest(BaseModel):
    order_id: int | None = Field(default=None)

    pagination: Pagination


class UpdateOrderPartRequest(BaseModel):
    quantity: int = Field(gt=0)
