import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.models.status import WatchStatus
from src.schemas.rating import RatingRead


class StatusUpdateRequest(BaseModel):
    status: WatchStatus
    score: int | None = Field(default=None, ge=1, le=10)
    review_text: str | None = None


class UserMovieStatusRead(BaseModel):
    status_id: int
    user_id: uuid.UUID
    movie_id: uuid.UUID
    status: WatchStatus
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StatusUpdateResponse(BaseModel):
    movie_status: UserMovieStatusRead
    rating: RatingRead | None = None
