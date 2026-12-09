import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from src.models.status import WatchStatus


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    initial_watchlist_movie_ids: list[uuid.UUID] = Field(default_factory=list)

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Username cannot be blank.")
        return cleaned


class UserRead(BaseModel):
    user_id: uuid.UUID
    username: str
    email: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WatchlistItemRead(BaseModel):
    status_id: int
    movie_id: uuid.UUID
    movie_title: str
    release_year: int
    status: WatchStatus
    updated_at: datetime


class UserDetailRead(UserRead):
    initial_watchlist: list[WatchlistItemRead] = Field(default_factory=list)
