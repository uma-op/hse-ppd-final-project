from fastapi import APIRouter, Depends, Response, status

from app.api.deps import CurrentUser, DbSession, get_current_user
from app.api.responses import FeedbackPageResponse, FeedbackResponse
from app.models.feedback import CreateFeedbackRequest, GetFeedbacksRequest
from app.services.feedbacks import FeedbackService

router = APIRouter(
    prefix="/feedbacks",
    tags=["feedbacks"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "/create", status_code=status.HTTP_201_CREATED, response_model=FeedbackResponse
)
async def create_feedback(
    request: CreateFeedbackRequest, session: DbSession, user: CurrentUser
) -> FeedbackResponse:
    """Создаёт отзыв на свою оформленную позицию."""
    return FeedbackService(session).create(user, request)


@router.post("/get", response_model=FeedbackPageResponse)
async def get_feedbacks(
    request: GetFeedbacksRequest, session: DbSession
) -> FeedbackPageResponse:
    """Возвращает страницу отзывов по фильтрам из тела запроса."""
    page = FeedbackService(session).get_list(request)
    return FeedbackPageResponse(
        feedbacks=page.items, offset=page.offset, limit=page.limit
    )


@router.get("/get/{id}", response_model=FeedbackResponse)
async def get_feedback(id: int, session: DbSession) -> FeedbackResponse:
    """Возвращает отзыв по идентификатору."""
    return FeedbackService(session).get(id)


@router.delete("/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_feedback(id: int, session: DbSession, user: CurrentUser) -> Response:
    """Удаляет свой отзыв."""
    FeedbackService(session).delete(user, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
