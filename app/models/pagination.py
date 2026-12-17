from pydantic import BaseModel, Field


class Pagination(BaseModel):
    """Смещение и размер страницы. Размер больше 1 и не больше 100."""

    offset: int = Field(ge=0)
    # gt=1: страница из одной записи не проходит валидацию.
    limit: int = Field(gt=1, le=100)
