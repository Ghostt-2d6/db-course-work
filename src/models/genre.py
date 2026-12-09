from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Identity, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base

if TYPE_CHECKING:
    from src.models.movie import Movie


class Genre(Base):
    __tablename__ = "genres"

    genre_id: Mapped[int] = mapped_column(
        Integer,
        Identity(always=False),
        primary_key=True,
    )
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    movies: Mapped[list[Movie]] = relationship(
        secondary="movie_genres",
        back_populates="genres",
    )
