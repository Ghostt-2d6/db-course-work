import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RatingCreate(BaseModel):
    user_id: uuid.UUID
    movie_id: uuid.UUID
    score: int = Field(..., ge=1, le=10)
    review_text: str | None = None


class RatingUpdate(BaseModel):
    score: int = Field(..., ge=1, le=10)
    review_text: str | None = None
    expected_version: int = Field(..., ge=1)


class RatingRead(BaseModel):
    rating_id: int
    user_id: uuid.UUID
    movie_id: uuid.UUID
    score: int
    review_text: str | None = None
    version: int
    rated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RatingHistoryRead(BaseModel):
    history_id: int
    rating_id: int
    user_id: uuid.UUID
    movie_id: uuid.UUID
    old_score: int
    new_score: int
    changed_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RatingWithDetailsRead(BaseModel):
    rating_id: int
    user_id: uuid.UUID
    username: str
    movie_id: uuid.UUID
    movie_title: str
    release_year: int
    score: int
    review_text: str | None = None
    version: int
    rated_at: datetime
