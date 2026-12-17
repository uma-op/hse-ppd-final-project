from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.categories import (
    CreateCategoryRequest,
    GetCategoriesRequest,
    UpdateCategoryRequest,
)
from app.schemas.categories import Category
from app.schemas.users import User
from app.services.common import Service, like_pattern, require_admin
from app.services.exceptions import NotFoundError
from app.services.results import Page


class CategoryService(Service):
    """Категории товаров. Менять их может только администратор."""

    def __init__(self, session: Session) -> None:
        """Сохраняет сессию базы данных."""
        super().__init__(session)

    def create(self, actor: User, request: CreateCategoryRequest) -> Category:
        """Создаёт категорию. Доступно только администратору."""
        require_admin(actor)
        category = Category(name=request.name)
        self.session.add(category)
        self.commit()
        return category

    def get_list(self, request: GetCategoriesRequest) -> Page[Category]:
        """Возвращает страницу категорий. Если передано имя, ищет по подстроке."""
        statement = select(Category).order_by(Category.id)
        if request.name:
            statement = statement.where(
                Category.name.ilike(like_pattern(request.name), escape="\\")
            )
        statement = statement.offset(request.pagination.offset).limit(
            request.pagination.limit
        )
        return Page(
            items=list(self.session.scalars(statement).all()),
            offset=request.pagination.offset,
            limit=request.pagination.limit,
        )

    def get(self, category_id: int) -> Category:
        """Возвращает категорию по идентификатору."""
        return self._get(category_id)

    def update(
        self, actor: User, category_id: int, request: UpdateCategoryRequest
    ) -> Category:
        """Обновляет только переданные поля категории."""
        require_admin(actor)
        category = self._get(category_id)
        changes = request.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(category, field, value)
        self.commit()
        return category

    def delete(self, actor: User, category_id: int) -> None:
        """Удаляет категорию. Доступно только администратору."""
        require_admin(actor)
        category = self._get(category_id)
        self.session.delete(category)
        self.commit()

    def _get(self, category_id: int) -> Category:
        """Возвращает категорию или сообщает, что её нет."""
        category = self.session.get(Category, category_id)
        if category is None:
            raise NotFoundError("Category not found")
        return category
