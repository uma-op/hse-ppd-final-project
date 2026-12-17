class ServiceError(Exception):
    """Ошибка предметной области. API кладёт её текст в поле detail."""

    def __init__(self, message: str) -> None:
        """Сохраняет текст, который уйдёт клиенту."""
        self.message = message
        super().__init__(message)


class NotFoundError(ServiceError):
    """Запись не найдена. API отвечает 404."""


class ForbiddenError(ServiceError):
    """Действие запрещено текущему пользователю. API отвечает 403."""


class UnauthorizedError(ServiceError):
    """Нет действующего токена или пароль неверен. API отвечает 401."""


class ConflictError(ServiceError):
    """Операция противоречит текущему состоянию данных. API отвечает 409."""
