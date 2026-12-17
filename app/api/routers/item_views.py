from fastapi import APIRouter, Depends

from app.api.deps import CurrentUser, DbSession, get_current_user
from app.api.responses import ItemViewPageResponse
from app.models.item_views import GetItemViewsRequest
from app.services.item_views import ItemViewService

router = APIRouter(
    prefix="/item-views",
    tags=["item-views"],
    dependencies=[Depends(get_current_user)],
)


@router.post("/get", response_model=ItemViewPageResponse)
async def get_item_views(
    request: GetItemViewsRequest, session: DbSession, user: CurrentUser
) -> ItemViewPageResponse:
    """Возвращает историю просмотров текущего пользователя."""
    page = ItemViewService(session).get_list(user, request)
    return ItemViewPageResponse(
        item_views=page.items, offset=page.offset, limit=page.limit
    )
