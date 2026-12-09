from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base

if TYPE_CHECKING:
    from src.models.genre import Genre
    from src.models.person import Person
    from src.models.rating import Rating, RatingHistory
    from src.models.status import UserMovieStatus


class MovieGenre(Base):
    __tablename__ = "movie_genres"

    movie_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("movies.movie_id", ondelete="CASCADE"),
        primary_key=True,
    )
    genre_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("genres.genre_id", ondelete="RESTRICT"),
        primary_key=True,
    )


class MovieDirector(Base):
    __tablename__ = "movie_directors"

    movie_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("movies.movie_id", ondelete="CASCADE"),
        primary_key=True,
    )
    person_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("persons.person_id", ondelete="RESTRICT"),
        primary_key=True,
    )


class MovieActor(Base):
    __tablename__ = "movie_actors"

    movie_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("movies.movie_id", ondelete="CASCADE"),
        primary_key=True,
    )
    person_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("persons.person_id", ondelete="RESTRICT"),
        primary_key=True,
    )
    role_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    movie: Mapped[Movie] = relationship(back_populates="actor_credits")
    person: Mapped[Person] = relationship(back_populates="acting_credits")


class Movie(Base):
    __tablename__ = "movies"
    __table_args__ = (
        CheckConstraint("release_year >= 1888", name="release_year"),
        CheckConstraint("duration_minutes > 0", name="duration_minutes"),
        CheckConstraint("version >= 1", name="version"),
    )

    movie_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    release_year: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    synopsis: Mapped[str | None] = mapped_column(Text, nullable=True)
    poster_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    version: Mapped[int] = mapped_column(
        Integer,
        default=1,
        server_default=text("1"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=text("NOW()"),
        nullable=False,
    )

    genres: Mapped[list[Genre]] = relationship(
        secondary="movie_genres",
        back_populates="movies",
    )
    directors: Mapped[list[Person]] = relationship(
        secondary="movie_directors",
        back_populates="directed_movies",
    )
    actor_credits: Mapped[list[MovieActor]] = relationship(
        back_populates="movie",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    ratings: Mapped[list[Rating]] = relationship(
        back_populates="movie",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    rating_history: Mapped[list[RatingHistory]] = relationship(
        back_populates="movie",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    user_statuses: Mapped[list[UserMovieStatus]] = relationship(
        back_populates="movie",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
