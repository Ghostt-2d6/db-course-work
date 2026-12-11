from __future__ import annotations

import uuid

from sqlalchemy import desc, func, select, update
from sqlalchemy.orm import Session

from src.models.movie import Movie
from src.models.rating import Rating, RatingHistory
from src.models.user import User


class RatingRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, rating_id: int) -> Rating | None:
        return self.db.scalar(select(Rating).where(Rating.rating_id == rating_id))

    def get_by_user_and_movie(
        self,
        user_id: uuid.UUID,
        movie_id: uuid.UUID,
    ) -> Rating | None:
        stmt = select(Rating).where(
            Rating.user_id == user_id,
            Rating.movie_id == movie_id,
        )
        return self.db.scalar(stmt)

    def create_rating(
        self,
        user_id: uuid.UUID,
        movie_id: uuid.UUID,
        score: int,
        review_text: str | None = None,
    ) -> Rating:
        rating = Rating(
            user_id=user_id,
            movie_id=movie_id,
            score=score,
            review_text=review_text,
        )
        self.db.add(rating)
        self.db.flush()
        return rating

    def update_rating_optimistic(
        self,
        rating_id: int,
        expected_version: int,
        new_score: int,
        new_review_text: str | None,
    ) -> Rating | None:
        stmt = (
            update(Rating)
            .where(
                Rating.rating_id == rating_id,
                Rating.version == expected_version,
            )
            .values(
                score=new_score,
                review_text=new_review_text,
                version=Rating.version + 1,
                rated_at=func.now(),
            )
            .returning(Rating)
        )
        updated = self.db.scalar(stmt)
        if updated is not None:
            self.db.flush()
            self.db.refresh(updated)
        return updated

    def create_history_entry(
        self,
        rating_id: int,
        user_id: uuid.UUID,
        movie_id: uuid.UUID,
        old_score: int,
        new_score: int,
    ) -> RatingHistory:
        entry = RatingHistory(
            rating_id=rating_id,
            user_id=user_id,
            movie_id=movie_id,
            old_score=old_score,
            new_score=new_score,
        )
        self.db.add(entry)
        self.db.flush()
        return entry

    def get_history_for_rating(self, rating_id: int) -> list[RatingHistory]:
        stmt = (
            select(RatingHistory)
            .where(RatingHistory.rating_id == rating_id)
            .order_by(desc(RatingHistory.changed_at), desc(RatingHistory.history_id))
        )
        return list(self.db.scalars(stmt).all())

    def get_user_ratings(
        self,
        user_id: uuid.UUID | None = None,
        min_score: int = 1,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        base_stmt = (
            select(
                Rating.rating_id,
                Rating.user_id,
                User.username,
                Rating.movie_id,
                Movie.title.label("movie_title"),
                Movie.release_year,
                Rating.score,
                Rating.review_text,
                Rating.version,
                Rating.rated_at,
            )
            .join(User, Rating.user_id == User.user_id)
            .join(Movie, Rating.movie_id == Movie.movie_id)
            .where(
                User.deleted_at.is_(None),
                Rating.score >= min_score,
            )
        )
        if user_id is not None:
            base_stmt = base_stmt.where(Rating.user_id == user_id)

        count_stmt = select(func.count()).select_from(base_stmt.subquery())
        total = int(self.db.scalar(count_stmt) or 0)

        items_stmt = (
            base_stmt.order_by(desc(Rating.score), desc(Rating.rated_at))
            .limit(limit)
            .offset(offset)
        )
        rows = [dict(row) for row in self.db.execute(items_stmt).mappings().all()]
        return rows, total
