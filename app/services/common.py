from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.schemas.users import User
from app.services.exceptions import ConflictError, ForbiddenError


def like_pattern(value: str) -> str:
    """Собирает шаблон ILIKE для поиска по подстроке.

    Символы ``\\``, ``%`` и ``_`` экранируются, чтобы текст фильтра
    не стал частью шаблона.
    """
    escaped = value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def require_admin(user: User) -> None:
    """Пропускает только администратора."""
    if not user.is_admin:
        raise ForbiddenError("Admin only")


class Service:
    """Общая работа сервиса с сессией: фиксация изменений и перевод ошибок базы."""

    def __init__(self, session: Session) -> None:
        """Сохраняет сессию, в которой сервис читает и записывает данные."""
        self.session = session

    def flush(self) -> None:
        """Отправляет изменения в транзакцию, не завершая её.

        Нарушение ограничения базы становится конфликтом предметной области.
        """
        try:
            self.session.flush()
        except IntegrityError:
            self.session.rollback()
            raise ConflictError("Operation conflicts with existing data") from None

    def commit(self) -> None:
        """Фиксирует транзакцию.

        Нарушение ограничения базы откатывается и становится конфликтом.
        """
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise ConflictError("Operation conflicts with existing data") from None
