from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.feedback import CreateFeedbackRequest, GetFeedbacksRequest
from app.schemas.feedbacks import Feedback
from app.schemas.order_parts import OrderPart
from app.schemas.orders import Order
from app.schemas.users import User
from app.services.common import Service
from app.services.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.services.ratings import recalculate_item_rating
from app.services.results import Page


class FeedbackService(Service):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def create(self, user: User, request: CreateFeedbackRequest) -> Feedback:
        part = self._own_placed_part(user, request.order_part_id)
        feedback = Feedback(
            order_part_id=part.id,
            user_id=user.id,
            timestamp=datetime.now(timezone.utc),
            content=request.content,
            rating=request.rating,
        )
        self.session.add(feedback)
        self.flush()
        recalculate_item_rating(self.session, part.item_id)
        self.commit()
        return feedback

    def get_list(self, request: GetFeedbacksRequest) -> Page[Feedback]:
        statement = select(Feedback).order_by(Feedback.timestamp.desc(), Feedback.id)
        if request.order_part_id is not None:
            statement = statement.where(Feedback.order_part_id == request.order_part_id)
        if request.user_id is not None:
            statement = statement.where(Feedback.user_id == request.user_id)
        if request.item_id is not None:
            statement = statement.join(
                OrderPart, OrderPart.id == Feedback.order_part_id
            ).where(OrderPart.item_id == request.item_id)
        statement = statement.offset(request.pagination.offset).limit(
            request.pagination.limit
        )
        return Page(
            items=list(self.session.scalars(statement).all()),
            offset=request.pagination.offset,
            limit=request.pagination.limit,
        )

    def get(self, feedback_id: int) -> Feedback:
        return self._get(feedback_id)

    def delete(self, user: User, feedback_id: int) -> None:
        feedback = self._get(feedback_id)
        if feedback.user_id != user.id:
            raise ForbiddenError("Feedback belongs to another user")
        part = self.session.get(OrderPart, feedback.order_part_id)
        self.session.delete(feedback)
        self.flush()
        if part is not None:
            recalculate_item_rating(self.session, part.item_id)
        self.commit()

    def _own_placed_part(self, user: User, part_id: int) -> OrderPart:
        part = self.session.get(OrderPart, part_id)
        if part is None:
            raise NotFoundError("Order part not found")
        order = self.session.get(Order, part.order_id)
        if order is None or order.user_id != user.id:
            raise NotFoundError("Order part not found")
        if order.placement_timestamp is None:
            raise ConflictError("Order is not placed")
        return part

    def _get(self, feedback_id: int) -> Feedback:
        feedback = self.session.get(Feedback, feedback_id)
        if feedback is None:
            raise NotFoundError("Feedback not found")
        return feedback
