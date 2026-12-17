from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.item import CreateItemRequest, GetItemsRequest, UpdateItemRequest
from app.schemas.categories import Category
from app.schemas.items import Item
from app.schemas.users import User
from app.services.common import Service, like_pattern, require_admin
from app.services.exceptions import NotFoundError
from app.services.item_views import record_view
from app.services.results import Page


class ItemService(Service):
    """Каталог товаров. Менять его может только администратор."""

    def __init__(self, session: Session) -> None:
        """Сохраняет сессию базы данных."""
        super().__init__(session)

    def create(self, actor: User, request: CreateItemRequest) -> Item:
        """Создаёт товар в существующей категории.

        Рейтинг не приходит от администратора: его считают отзывы.
        Пока отзывов нет, поле остаётся пустым.
        """
        require_admin(actor)
        self._require_category(request.category_id)
        item = Item(
            name=request.name,
            price=request.price,
            category_id=request.category_id,
            rating=None,
        )
        self.session.add(item)
        self.commit()
        return item

    def get_list(self, request: GetItemsRequest) -> Page[Item]:
        """Возвращает страницу товаров по имени, категории, цене и рейтингу."""
        statement = select(Item).order_by(Item.id)
        if request.name:
            statement = statement.where(
                Item.name.ilike(like_pattern(request.name), escape="\\")
            )
        if request.category is not None:
            statement = statement.where(Item.category_id == request.category)
        if request.price is not None:
            if request.price.lower_bound is not None:
                statement = statement.where(Item.price >= request.price.lower_bound)
            if request.price.upper_bound is not None:
                statement = statement.where(Item.price <= request.price.upper_bound)
        if request.rating is not None:
            # Сравнение >= отсекает товары без отзывов: у них rating IS NULL.
            statement = statement.where(Item.rating >= request.rating)
        statement = statement.offset(request.pagination.offset).limit(
            request.pagination.limit
        )
        return Page(
            items=list(self.session.scalars(statement).all()),
            offset=request.pagination.offset,
            limit=request.pagination.limit,
        )

    def get(self, user: User, item_id: int) -> Item:
        """Возвращает товар и записывает его просмотр этим пользователем."""
        item = self._get(item_id)
        record_view(self.session, user.id, item.id)
        self.commit()
        return item

    def update(self, actor: User, item_id: int, request: UpdateItemRequest) -> Item:
        """Обновляет только переданные поля товара."""
        require_admin(actor)
        item = self._get(item_id)
        changes = request.model_dump(exclude_unset=True)
        if "category_id" in changes:
            self._require_category(changes["category_id"])
        for field, value in changes.items():
            setattr(item, field, value)
        self.commit()
        return item

    def delete(self, actor: User, item_id: int) -> None:
        """Удаляет товар. Доступно только администратору."""
        require_admin(actor)
        item = self._get(item_id)
        self.session.delete(item)
        self.commit()

    def _get(self, item_id: int) -> Item:
        """Возвращает товар или сообщает, что его нет."""
        item = self.session.get(Item, item_id)
        if item is None:
            raise NotFoundError("Item not found")
        return item

    def _require_category(self, category_id: int) -> None:
        """Проверяет, что категория для товара существует."""
        if self.session.get(Category, category_id) is None:
            raise NotFoundError("Category not found")
