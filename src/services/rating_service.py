from __future__ import annotations

import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.core.exceptions import ConflictError, NotFoundError
from src.core.validators import validate_score
from src.repositories.movie_repository import MovieRepository
from src.repositories.rating_repository import RatingRepository
from src.repositories.user_repository import UserRepository
from src.schemas.common import PaginatedResponse
from src.schemas.rating import (
    RatingCreate,
    RatingHistoryRead,
    RatingRead,
    RatingUpdate,
    RatingWithDetailsRead,
)


class RatingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.rating_repo = RatingRepository(db)
        self.user_repo = UserRepository(db)
        self.movie_repo = MovieRepository(db)

    def create_rating(self, payload: RatingCreate) -> RatingRead:
        validate_score(payload.score)

        user = self.user_repo.get_active_by_id(payload.user_id)
        if user is None:
            raise NotFoundError(f"Active user '{payload.user_id}' not found.")

        movie = self.movie_repo.get_by_id(payload.movie_id)
        if movie is None:
            raise NotFoundError(f"Movie '{payload.movie_id}' not found.")

        existing = self.rating_repo.get_by_user_and_movie(payload.user_id, payload.movie_id)
        if existing is not None:
            raise ConflictError(
                "User has already rated this movie. Use PUT /api/ratings/{rating_id} to update it."
            )

        try:
            rating = self.rating_repo.create_rating(
                user_id=payload.user_id,
                movie_id=payload.movie_id,
                score=payload.score,
                review_text=payload.review_text,
            )
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(f"Rating conflict: {exc.orig}") from exc
        except Exception:
            self.db.rollback()
            raise

        return RatingRead.model_validate(rating)

    def update_rating(self, rating_id: int, payload: RatingUpdate) -> RatingRead:
        validate_score(payload.score)

        current = self.rating_repo.get_by_id(rating_id)
        if current is None:
            raise NotFoundError(f"Rating '{rating_id}' not found.")

        active_user = self.user_repo.get_active_by_id(current.user_id)
        if active_user is None:
            raise NotFoundError("Cannot update a rating belonging to a deleted user.")

        old_score = current.score
        user_id = current.user_id
        movie_id = current.movie_id

        try:
            updated = self.rating_repo.update_rating_optimistic(
                rating_id=rating_id,
                expected_version=payload.expected_version,
                new_score=payload.score,
                new_review_text=payload.review_text,
            )
            if updated is None:
                self.db.rollback()
                raise ConflictError(
                    f"Optimistic locking conflict on rating '{rating_id}': "
                    f"expected version {payload.expected_version} does not match current version."
                )

            if old_score != payload.score:
                self.rating_repo.create_history_entry(
                    rating_id=rating_id,
                    user_id=user_id,
                    movie_id=movie_id,
                    old_score=old_score,
                    new_score=payload.score,
                )

            self.db.commit()
        except ConflictError:
            raise
        except Exception:
            self.db.rollback()
            raise

        return RatingRead.model_validate(updated)

    def get_rating_history(self, rating_id: int) -> list[RatingHistoryRead]:
        rating = self.rating_repo.get_by_id(rating_id)
        if rating is None:
            raise NotFoundError(f"Rating '{rating_id}' not found.")

        entries = self.rating_repo.get_history_for_rating(rating_id)
        return [RatingHistoryRead.model_validate(entry) for entry in entries]

    def get_user_ratings(
        self,
        user_id: uuid.UUID | None = None,
        min_score: int = 1,
        limit: int = 20,
        offset: int = 0,
    ) -> PaginatedResponse[RatingWithDetailsRead]:
        validate_score(min_score)
        if user_id is not None:
            user = self.user_repo.get_active_by_id(user_id)
            if user is None:
                raise NotFoundError(f"Active user '{user_id}' not found.")

        rows, total = self.rating_repo.get_user_ratings(
            user_id=user_id,
            min_score=min_score,
            limit=limit,
            offset=offset,
        )
        return PaginatedResponse[RatingWithDetailsRead](
            items=[RatingWithDetailsRead(**row) for row in rows],
            total=total,
            limit=limit,
            offset=offset,
        )
