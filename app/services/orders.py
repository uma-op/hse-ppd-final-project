from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.orders import GetOrdersRequest
from app.schemas.order_parts import OrderPart
from app.schemas.orders import Order
from app.schemas.users import User
from app.services.common import Service
from app.services.exceptions import ConflictError, NotFoundError
from app.services.results import OrderWithParts, Page


class OrderService(Service):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def get_list(self, user: User, request: GetOrdersRequest) -> Page[Order]:
        statement = select(Order).where(Order.user_id == user.id).order_by(Order.id)
        if request.placed is True:
            statement = statement.where(Order.placement_timestamp.is_not(None))
        elif request.placed is False:
            statement = statement.where(Order.placement_timestamp.is_(None))
        statement = statement.offset(request.pagination.offset).limit(
            request.pagination.limit
        )
        return Page(
            items=list(self.session.scalars(statement).all()),
            offset=request.pagination.offset,
            limit=request.pagination.limit,
        )

    def get(self, user: User, order_id: int) -> OrderWithParts:
        order = self._own_order(user, order_id)
        parts = list(
            self.session.scalars(
                select(OrderPart)
                .where(OrderPart.order_id == order.id)
                .order_by(OrderPart.id)
            ).all()
        )
        return OrderWithParts(order=order, order_parts=parts)

    def place(self, user: User, order_id: int) -> Order:
        order = self._own_order(user, order_id)
        if order.placement_timestamp is not None:
            raise ConflictError("Order is already placed")
        has_part = self.session.scalar(
            select(OrderPart.id).where(OrderPart.order_id == order.id).limit(1)
        )
        if has_part is None:
            raise ConflictError("Order must contain at least one item")
        order.placement_timestamp = datetime.now(timezone.utc)
        self.commit()
        return order

    def delete(self, user: User, order_id: int) -> None:
        order = self._own_order(user, order_id)
        if order.placement_timestamp is not None:
            raise ConflictError("Placed order cannot be deleted")
        parts = self.session.scalars(
            select(OrderPart).where(OrderPart.order_id == order.id)
        ).all()
        for part in parts:
            self.session.delete(part)
        self.session.delete(order)
        self.commit()

    def _own_order(self, user: User, order_id: int) -> Order:
        order = self.session.get(Order, order_id)
        if order is None or order.user_id != user.id:
            raise NotFoundError("Order not found")
        return order
