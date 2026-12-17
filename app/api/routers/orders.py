from fastapi import APIRouter, Depends, Response, status

from app.api.deps import CurrentUser, DbSession, get_current_user
from app.api.responses import OrderDetailsResponse, OrderPageResponse, OrderResponse
from app.models.orders import GetOrdersRequest
from app.services.orders import OrderService

router = APIRouter(
    prefix="/orders", tags=["orders"], dependencies=[Depends(get_current_user)]
)


@router.post("/get", response_model=OrderPageResponse)
async def get_orders(
    request: GetOrdersRequest, session: DbSession, user: CurrentUser
) -> OrderPageResponse:
    """Возвращает заказы текущего пользователя."""
    page = OrderService(session).get_list(user, request)
    return OrderPageResponse(orders=page.items, offset=page.offset, limit=page.limit)


@router.get("/get/{id}", response_model=OrderDetailsResponse)
async def get_order(
    id: int, session: DbSession, user: CurrentUser
) -> OrderDetailsResponse:
    """Возвращает свой заказ вместе с позициями."""
    result = OrderService(session).get(user, id)
    return OrderDetailsResponse(
        id=result.order.id,
        user_id=result.order.user_id,
        placement_timestamp=result.order.placement_timestamp,
        total_price=result.order.total_price,
        order_parts=result.order_parts,
    )


@router.post("/place/{id}", response_model=OrderResponse)
async def place_order(id: int, session: DbSession, user: CurrentUser) -> OrderResponse:
    """Оформляет свою корзину."""
    return OrderService(session).place(user, id)


@router.delete("/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(id: int, session: DbSession, user: CurrentUser) -> Response:
    """Удаляет свою корзину. Оформленный заказ этим методом не удаляется."""
    OrderService(session).delete(user, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
