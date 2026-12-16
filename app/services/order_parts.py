from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order_parts import (
    CreateOrderPartRequest,
    GetOrderPartsRequest,
    UpdateOrderPartRequest,
)
from app.schemas.items import Item
from app.schemas.order_parts import OrderPart
from app.schemas.orders import Order
from app.schemas.users import User
from app.services.common import Service
from app.services.exceptions import ConflictError, NotFoundError
from app.services.pricing import recalculate_total_price
from app.services.results import CreatedOrderPart, Page


class OrderPartService(Service):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def create(self, user: User, request: CreateOrderPartRequest) -> CreatedOrderPart:
        if self.session.get(Item, request.item_id) is None:
            raise NotFoundError("Item not found")
        order = self._open_order(user.id)
        if order is None:
            order = Order(
                user_id=user.id,
                placement_timestamp=None,
                total_price=0,
            )
            self.session.add(order)
            self.flush()
        part = OrderPart(
            item_id=request.item_id,
            order_id=order.id,
            quantity=request.quantity,
        )
        self.session.add(part)
        self.flush()
        recalculate_total_price(self.session, order)
        self.commit()
        return CreatedOrderPart(order=order, order_part=part)

    def get_list(self, user: User, request: GetOrderPartsRequest) -> Page[OrderPart]:
        statement = (
            select(OrderPart)
            .join(Order, Order.id == OrderPart.order_id)
            .where(Order.user_id == user.id)
            .order_by(OrderPart.id)
        )
        if request.order_id is not None:
            self._own_order(user, request.order_id)
            statement = statement.where(OrderPart.order_id == request.order_id)
        statement = statement.offset(request.pagination.offset).limit(
            request.pagination.limit
        )
        return Page(
            items=list(self.session.scalars(statement).all()),
            offset=request.pagination.offset,
            limit=request.pagination.limit,
        )

    def get(self, user: User, part_id: int) -> OrderPart:
        return self._own_part(user, part_id)

    def update(
        self, user: User, part_id: int, request: UpdateOrderPartRequest
    ) -> OrderPart:
        part = self._own_part(user, part_id)
        order = self._cart_order(user, part.order_id)
        part.quantity = request.quantity
        self.flush()
        recalculate_total_price(self.session, order)
        self.commit()
        return part

    def delete(self, user: User, part_id: int) -> None:
        part = self._own_part(user, part_id)
        order = self._cart_order(user, part.order_id)
        self.session.delete(part)
        self.flush()
        recalculate_total_price(self.session, order)
        self.commit()

    def _open_order(self, user_id: int) -> Order | None:
        return self.session.scalar(
            select(Order)
            .where(
                Order.user_id == user_id,
                Order.placement_timestamp.is_(None),
            )
            .order_by(Order.id)
            .limit(1)
        )

    def _own_order(self, user: User, order_id: int) -> Order:
        order = self.session.get(Order, order_id)
        if order is None or order.user_id != user.id:
            raise NotFoundError("Order not found")
        return order

    def _own_part(self, user: User, part_id: int) -> OrderPart:
        part = self.session.get(OrderPart, part_id)
        if part is None:
            raise NotFoundError("Order part not found")
        self._own_order(user, part.order_id)
        return part

    def _cart_order(self, user: User, order_id: int) -> Order:
        order = self._own_order(user, order_id)
        if order.placement_timestamp is not None:
            raise ConflictError("Order is already placed")
        return order
