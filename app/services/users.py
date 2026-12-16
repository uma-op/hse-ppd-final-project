from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.users import CreateUserRequest, GetUsersRequest, UpdateUserRequest
from app.schemas.users import User
from app.services.common import Service, like_pattern, require_admin
from app.services.exceptions import ConflictError, NotFoundError
from app.services.passwords import hash_password
from app.services.results import Page


class UserService(Service):
    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def create(self, actor: User, request: CreateUserRequest) -> User:
        require_admin(actor)
        self._ensure_login_is_free(request.login)
        user = User(
            first_name=request.first_name,
            last_name=request.last_name,
            email=request.email,
            login=request.login,
            password_hash=hash_password(request.password),
            is_admin=request.is_admin,
        )
        self.session.add(user)
        self.commit()
        return user

    def get_list(self, actor: User, request: GetUsersRequest) -> Page[User]:
        require_admin(actor)
        statement = select(User).order_by(User.id)
        if request.first_name:
            statement = statement.where(
                User.first_name.ilike(like_pattern(request.first_name), escape="\\")
            )
        if request.last_name:
            statement = statement.where(
                User.last_name.ilike(like_pattern(request.last_name), escape="\\")
            )
        if request.email:
            statement = statement.where(
                User.email.ilike(like_pattern(request.email), escape="\\")
            )
        if request.login:
            statement = statement.where(
                User.login.ilike(like_pattern(request.login), escape="\\")
            )
        statement = statement.offset(request.pagination.offset).limit(
            request.pagination.limit
        )
        return Page(
            items=list(self.session.scalars(statement).all()),
            offset=request.pagination.offset,
            limit=request.pagination.limit,
        )

    def get(self, actor: User, user_id: int) -> User:
        require_admin(actor)
        return self._get(user_id)

    def update(self, actor: User, user_id: int, request: UpdateUserRequest) -> User:
        require_admin(actor)
        user = self._get(user_id)
        changes = request.model_dump(exclude_unset=True)
        if "login" in changes and changes["login"] != user.login:
            self._ensure_login_is_free(changes["login"])
        password = changes.pop("password", None)
        if password is not None:
            user.password_hash = hash_password(password)
        for field, value in changes.items():
            setattr(user, field, value)
        self.commit()
        return user

    def delete(self, actor: User, user_id: int) -> None:
        require_admin(actor)
        user = self._get(user_id)
        self.session.delete(user)
        self.commit()

    def _get(self, user_id: int) -> User:
        user = self.session.get(User, user_id)
        if user is None:
            raise NotFoundError("User not found")
        return user

    def _ensure_login_is_free(self, login: str) -> None:
        existing = self.session.scalar(select(User.id).where(User.login == login))
        if existing is not None:
            raise ConflictError("Login already exists")
