from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Identity, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base

if TYPE_CHECKING:
    from src.models.movie import Movie, MovieActor


class Person(Base):
    __tablename__ = "persons"

    person_id: Mapped[int] = mapped_column(
        Integer,
        Identity(always=False),
        primary_key=True,
    )
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    directed_movies: Mapped[list[Movie]] = relationship(
        secondary="movie_directors",
        back_populates="directors",
    )
    acting_credits: Mapped[list[MovieActor]] = relationship(
        back_populates="person",
        passive_deletes=True,
    )
