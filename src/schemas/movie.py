import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.schemas.genre import GenreRead
from src.schemas.person import MovieActorInput, MovieActorRead, PersonRead


class MovieCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    release_year: int = Field(..., ge=1888, le=2100)
    duration_minutes: int = Field(..., gt=0, le=1440)
    synopsis: str | None = None
    poster_url: str | None = Field(default=None, max_length=500)
    genre_ids: list[int] = Field(..., min_length=1)
    director_ids: list[int] = Field(default_factory=list)
    actors: list[MovieActorInput] = Field(default_factory=list)

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Movie title cannot be blank.")
        return cleaned


class MovieRead(BaseModel):
    movie_id: uuid.UUID
    title: str
    release_year: int
    duration_minutes: int
    synopsis: str | None = None
    poster_url: str | None = None
    version: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MovieDetailRead(MovieRead):
    genres: list[GenreRead] = Field(default_factory=list)
    directors: list[PersonRead] = Field(default_factory=list)
    actors: list[MovieActorRead] = Field(default_factory=list)


class MovieByPersonRead(BaseModel):
    movie_id: uuid.UUID
    title: str
    release_year: int
    duration_minutes: int
    person_name: str
    credit_type: str
    role_name: str | None = None
