from pydantic import BaseModel, Field


class Pagination(BaseModel):
    offset: int = Field(ge=0)
    limit: int = Field(gt=1, le=100)
