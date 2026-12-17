from fastapi import APIRouter, Depends, Response, status

from app.api.deps import CurrentUser, DbSession, get_current_user
from app.api.responses import CategoryPageResponse, CategoryResponse
from app.models.categories import (
    CreateCategoryRequest,
    GetCategoriesRequest,
    UpdateCategoryRequest,
)
from app.services.categories import CategoryService

router = APIRouter(
    prefix="/categories",
    tags=["categories"],
    dependencies=[Depends(get_current_user)],
)


@router.post("/get", response_model=CategoryPageResponse)
async def get_categories(
    request: GetCategoriesRequest, session: DbSession
) -> CategoryPageResponse:
    """Возвращает страницу категорий."""
    page = CategoryService(session).get_list(request)
    return CategoryPageResponse(
        categories=page.items, offset=page.offset, limit=page.limit
    )


@router.get("/get/{id}", response_model=CategoryResponse)
async def get_category(id: int, session: DbSession) -> CategoryResponse:
    """Возвращает категорию по идентификатору."""
    return CategoryService(session).get(id)


@router.post(
    "/create", status_code=status.HTTP_201_CREATED, response_model=CategoryResponse
)
async def create_category(
    request: CreateCategoryRequest, session: DbSession, user: CurrentUser
) -> CategoryResponse:
    """Создаёт категорию. Доступно только администратору."""
    return CategoryService(session).create(user, request)


@router.post("/update/{id}", response_model=CategoryResponse)
async def update_category(
    id: int,
    request: UpdateCategoryRequest,
    session: DbSession,
    user: CurrentUser,
) -> CategoryResponse:
    """Обновляет имя категории. Доступно только администратору."""
    return CategoryService(session).update(user, id, request)


@router.delete("/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(id: int, session: DbSession, user: CurrentUser) -> Response:
    """Удаляет категорию. Доступно только администратору."""
    CategoryService(session).delete(user, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
