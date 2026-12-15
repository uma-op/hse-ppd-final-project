from pydantic import BaseModel, Field

from app.models.pagination import Pagination

ITEM_NAME_MAX_LENGTH = 256


class CreateItemRequest(BaseModel):
    name: str = Field(max_length=ITEM_NAME_MAX_LENGTH)
    price: float = Field(gt=0)
    category_id: int


class PriceFilter(BaseModel):
    lower_bound: float | None = Field(ge=0, default=None)
    upper_bound: float | None = Field(gt=0, default=None)


class GetItemsRequest(BaseModel):
    name: str | None = Field(default=None)
    category: int | None = Field(default=None)
    price: PriceFilter | None = Field(default=None)
    rating: int | None = Field(ge=0, default=None)

    pagination: Pagination


class GetItemRequest(BaseModel):
    pass


class UpdateItemRequest(BaseModel):
    id: int
    name: str | None = Field(max_length=ITEM_NAME_MAX_LENGTH, default=None)
    price: float | None = Field(gt=0, default=None)
    category_id: int | None = Field(default=None)


class DeleteItemRequest(BaseModel):
    pass
