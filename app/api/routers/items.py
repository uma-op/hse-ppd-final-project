from fastapi import APIRouter, Depends, Response, status

from app.api.deps import CurrentUser, DbSession, get_current_user
from app.api.responses import ItemPageResponse, ItemResponse
from app.models.item import CreateItemRequest, GetItemsRequest, UpdateItemRequest
from app.services.items import ItemService

router = APIRouter(
    prefix="/items", tags=["items"], dependencies=[Depends(get_current_user)]
)


@router.post("/get", response_model=ItemPageResponse)
async def get_items(request: GetItemsRequest, session: DbSession) -> ItemPageResponse:
    """Возвращает страницу товаров по фильтрам из тела запроса."""
    page = ItemService(session).get_list(request)
    return ItemPageResponse(items=page.items, offset=page.offset, limit=page.limit)


@router.get("/get/{id}", response_model=ItemResponse)
async def get_item(id: int, session: DbSession, user: CurrentUser) -> ItemResponse:
    """Возвращает товар и записывает его просмотр."""
    return ItemService(session).get(user, id)


@router.post(
    "/create", status_code=status.HTTP_201_CREATED, response_model=ItemResponse
)
async def create_item(
    request: CreateItemRequest, session: DbSession, user: CurrentUser
) -> ItemResponse:
    """Создаёт товар. Доступно только администратору."""
    return ItemService(session).create(user, request)


@router.post("/update/{id}", response_model=ItemResponse)
async def update_item(
    id: int, request: UpdateItemRequest, session: DbSession, user: CurrentUser
) -> ItemResponse:
    """Обновляет переданные поля товара. Доступно только администратору."""
    return ItemService(session).update(user, id, request)


@router.delete("/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(id: int, session: DbSession, user: CurrentUser) -> Response:
    """Удаляет товар. Доступно только администратору."""
    ItemService(session).delete(user, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
