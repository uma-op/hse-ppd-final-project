from fastapi import APIRouter, Depends, Response, status

from app.api.deps import CurrentUser, DbSession, get_current_user
from app.api.responses import (
    CreatedOrderPartResponse,
    OrderPartPageResponse,
    OrderPartResponse,
)
from app.models.order_parts import (
    CreateOrderPartRequest,
    GetOrderPartsRequest,
    UpdateOrderPartRequest,
)
from app.services.order_parts import OrderPartService

router = APIRouter(
    prefix="/order-parts",
    tags=["order-parts"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "/create",
    status_code=status.HTTP_201_CREATED,
    response_model=CreatedOrderPartResponse,
)
async def create_order_part(
    request: CreateOrderPartRequest, session: DbSession, user: CurrentUser
) -> CreatedOrderPartResponse:
    """Добавляет позицию в корзину и возвращает её вместе с заказом."""
    result = OrderPartService(session).create(user, request)
    return CreatedOrderPartResponse(order=result.order, order_part=result.order_part)


@router.post("/get", response_model=OrderPartPageResponse)
async def get_order_parts(
    request: GetOrderPartsRequest, session: DbSession, user: CurrentUser
) -> OrderPartPageResponse:
    """Возвращает позиции заказов текущего пользователя."""
    page = OrderPartService(session).get_list(user, request)
    return OrderPartPageResponse(
        order_parts=page.items, offset=page.offset, limit=page.limit
    )


@router.get("/get/{id}", response_model=OrderPartResponse)
async def get_order_part(
    id: int, session: DbSession, user: CurrentUser
) -> OrderPartResponse:
    """Возвращает свою позицию заказа."""
    return OrderPartService(session).get(user, id)


@router.post("/update/{id}", response_model=OrderPartResponse)
async def update_order_part(
    id: int,
    request: UpdateOrderPartRequest,
    session: DbSession,
    user: CurrentUser,
) -> OrderPartResponse:
    """Меняет количество позиции в корзине."""
    return OrderPartService(session).update(user, id, request)


@router.delete("/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order_part(id: int, session: DbSession, user: CurrentUser) -> Response:
    """Удаляет позицию из корзины."""
    OrderPartService(session).delete(user, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
