from pydantic import BaseModel, Field

from app.models.pagination import Pagination


class GetOrdersRequest(BaseModel):
    """Фильтр заказов.

    True оставляет оформленные, False оставляет корзину, пустое значение оставляет все.
    """

    placed: bool | None = Field(default=None)

    pagination: Pagination
