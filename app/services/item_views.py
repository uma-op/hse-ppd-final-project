from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.item_views import GetItemViewsRequest
from app.schemas.item_views import ItemView
from app.schemas.users import User
from app.services.common import Service
from app.services.results import Page


def record_view(session: Session, user_id: int, item_id: int) -> None:
    session.add(
        ItemView(
            item_id=item_id,
            user_id=user_id,
            timestamp=datetime.now(timezone.utc),
        )
    )


class ItemViewService(Service):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def get_list(self, user: User, request: GetItemViewsRequest) -> Page[ItemView]:
        statement = (
            select(ItemView)
            .where(ItemView.user_id == user.id)
            .order_by(ItemView.timestamp.desc(), ItemView.id.desc())
            .offset(request.pagination.offset)
            .limit(request.pagination.limit)
        )
        return Page(
            items=list(self.session.scalars(statement).all()),
            offset=request.pagination.offset,
            limit=request.pagination.limit,
        )
