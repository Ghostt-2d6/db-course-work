from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base

if TYPE_CHECKING:
    from src.models.movie import Movie
    from src.models.user import User


class WatchStatus(str, enum.Enum):
    WATCH_LATER = "WATCH_LATER"
    WATCHED = "WATCHED"


class UserMovieStatus(Base):
    __tablename__ = "user_movie_statuses"
    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_user_movie_statuses_user_movie"),
        CheckConstraint("status IN ('WATCH_LATER', 'WATCHED')", name="status"),
    )

    status_id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=False),
        primary_key=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="RESTRICT"),
        nullable=False,
    )
    movie_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("movies.movie_id", ondelete="CASCADE"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=text("NOW()"),
        nullable=False,
    )

    user: Mapped[User] = relationship(back_populates="movie_statuses")
    movie: Mapped[Movie] = relationship(back_populates="user_statuses")
