from fastapi import APIRouter

from app.api.routers import (
    auth,
    categories,
    feedbacks,
    item_views,
    items,
    order_parts,
    orders,
    users,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(items.router)
api_router.include_router(categories.router)
api_router.include_router(item_views.router)
api_router.include_router(orders.router)
api_router.include_router(order_parts.router)
api_router.include_router(feedbacks.router)
api_router.include_router(users.router)
