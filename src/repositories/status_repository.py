from __future__ import annotations

import uuid

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from src.models.movie import Movie
from src.models.status import UserMovieStatus, WatchStatus


class StatusRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_for_update(
        self,
        user_id: uuid.UUID,
        movie_id: uuid.UUID,
    ) -> UserMovieStatus | None:
        stmt = (
            select(UserMovieStatus)
            .where(
                UserMovieStatus.user_id == user_id,
                UserMovieStatus.movie_id == movie_id,
            )
            .with_for_update()
        )
        return self.db.scalar(stmt)

    def create_status(
        self,
        user_id: uuid.UUID,
        movie_id: uuid.UUID,
        status: WatchStatus,
    ) -> UserMovieStatus:
        entry = UserMovieStatus(
            user_id=user_id,
            movie_id=movie_id,
            status=status.value,
        )
        self.db.add(entry)
        self.db.flush()
        return entry

    def update_status(
        self,
        entry: UserMovieStatus,
        new_status: WatchStatus,
    ) -> UserMovieStatus:
        entry.status = new_status.value
        entry.updated_at = func.now()
        self.db.flush()
        self.db.refresh(entry)
        return entry

    def get_user_watchlist(
        self,
        user_id: uuid.UUID,
        status: WatchStatus | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        base_stmt = (
            select(
                UserMovieStatus.status_id,
                UserMovieStatus.movie_id,
                Movie.title.label("movie_title"),
                Movie.release_year,
                UserMovieStatus.status,
                UserMovieStatus.updated_at,
            )
            .join(Movie, UserMovieStatus.movie_id == Movie.movie_id)
            .where(UserMovieStatus.user_id == user_id)
        )
        if status is not None:
            base_stmt = base_stmt.where(UserMovieStatus.status == status.value)

        count_stmt = select(func.count()).select_from(base_stmt.subquery())
        total = int(self.db.scalar(count_stmt) or 0)

        items_stmt = (
            base_stmt.order_by(desc(UserMovieStatus.updated_at))
            .limit(limit)
            .offset(offset)
        )
        rows = [dict(row) for row in self.db.execute(items_stmt).mappings().all()]
        return rows, total
