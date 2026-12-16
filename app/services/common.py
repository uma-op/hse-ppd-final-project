from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.schemas.users import User
from app.services.exceptions import ConflictError, ForbiddenError


def like_pattern(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def require_admin(user: User) -> None:
    if not user.is_admin:
        raise ForbiddenError("Admin only")


class Service:
    def __init__(self, session: Session) -> None:
        self.session = session

    def flush(self) -> None:
        try:
            self.session.flush()
        except IntegrityError:
            self.session.rollback()
            raise ConflictError("Operation conflicts with existing data") from None

    def commit(self) -> None:
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise ConflictError("Operation conflicts with existing data") from None
