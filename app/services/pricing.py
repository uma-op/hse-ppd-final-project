from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.schemas.items import Item
from app.schemas.order_parts import OrderPart
from app.schemas.orders import Order


def recalculate_total_price(session: Session, order: Order) -> None:
    """Пересчитывает сумму заказа как price * quantity по его позициям.

    Берётся текущая цена в каталоге. Пустая корзина даёт ноль.
    """
    total = session.scalar(
        select(func.coalesce(func.sum(Item.price * OrderPart.quantity), 0))
        .select_from(OrderPart)
        .join(Item, Item.id == OrderPart.item_id)
        .where(OrderPart.order_id == order.id)
    )
    order.total_price = float(total or 0)
