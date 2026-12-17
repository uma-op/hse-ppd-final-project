from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.schemas.feedbacks import Feedback
from app.schemas.items import Item
from app.schemas.order_parts import OrderPart


def recalculate_item_rating(session: Session, item_id: int) -> None:
    """Ставит товару среднюю оценку его отзывов.

    Если отзывов не осталось, среднее пустое, и рейтинг товара тоже становится пустым.
    """
    item = session.get(Item, item_id)
    if item is None:
        return
    average = session.scalar(
        select(func.avg(Feedback.rating))
        .select_from(Feedback)
        .join(OrderPart, OrderPart.id == Feedback.order_part_id)
        .where(OrderPart.item_id == item_id)
    )
    item.rating = None if average is None else float(average)
