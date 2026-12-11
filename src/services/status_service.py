from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.core.exceptions import NotFoundError
from src.core.validators import validate_status_transition
from src.models.status import WatchStatus
from src.repositories.movie_repository import MovieRepository
from src.repositories.rating_repository import RatingRepository
from src.repositories.status_repository import StatusRepository
from src.repositories.user_repository import UserRepository
from src.schemas.common import PaginatedResponse
from src.schemas.rating import RatingRead
from src.schemas.status import (
    StatusUpdateRequest,
    StatusUpdateResponse,
    UserMovieStatusRead,
)
from src.schemas.user import WatchlistItemRead


class StatusService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.status_repo = StatusRepository(db)
        self.user_repo = UserRepository(db)
        self.movie_repo = MovieRepository(db)
        self.rating_repo = RatingRepository(db)

    def update_watch_status(
        self,
        user_id: uuid.UUID,
        movie_id: uuid.UUID,
        payload: StatusUpdateRequest,
    ) -> StatusUpdateResponse:
        user = self.user_repo.get_active_by_id(user_id)
        if user is None:
            raise NotFoundError(f"Active user '{user_id}' not found.")

        movie = self.movie_repo.get_by_id(movie_id)
        if movie is None:
            raise NotFoundError(f"Movie '{movie_id}' not found.")

        try:
            existing_status = self.status_repo.get_for_update(user_id, movie_id)
            current_enum = (
                WatchStatus(existing_status.status) if existing_status is not None else None
            )

            validate_status_transition(
                current_status=current_enum,
                new_status=payload.status,
                score=payload.score,
            )

            if existing_status is None:
                status_entry = self.status_repo.create_status(
                    user_id=user_id,
                    movie_id=movie_id,
                    status=payload.status,
                )
            else:
                status_entry = self.status_repo.update_status(
                    entry=existing_status,
                    new_status=payload.status,
                )

            rating_result: RatingRead | None = None
            if payload.status == WatchStatus.WATCHED and payload.score is not None:
                existing_rating = self.rating_repo.get_by_user_and_movie(user_id, movie_id)
                if existing_rating is None:
                    created_rating = self.rating_repo.create_rating(
                        user_id=user_id,
                        movie_id=movie_id,
                        score=payload.score,
                        review_text=payload.review_text,
                    )
                    rating_result = RatingRead.model_validate(created_rating)
                else:
                    old_score = existing_rating.score
                    updated_rating = self.rating_repo.update_rating_optimistic(
                        rating_id=existing_rating.rating_id,
                        expected_version=existing_rating.version,
                        new_score=payload.score,
                        new_review_text=payload.review_text,
                    )
                    if updated_rating is not None:
                        if old_score != payload.score:
                            self.rating_repo.create_history_entry(
                                rating_id=existing_rating.rating_id,
                                user_id=user_id,
                                movie_id=movie_id,
                                old_score=old_score,
                                new_score=payload.score,
                            )
                        rating_result = RatingRead.model_validate(updated_rating)

            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return StatusUpdateResponse(
            movie_status=UserMovieStatusRead.model_validate(status_entry),
            rating=rating_result,
        )

    def get_user_watchlist(
        self,
        user_id: uuid.UUID,
        status: WatchStatus | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> PaginatedResponse[WatchlistItemRead]:
        user = self.user_repo.get_active_by_id(user_id)
        if user is None:
            raise NotFoundError(f"Active user '{user_id}' not found.")

        rows, total = self.status_repo.get_user_watchlist(
            user_id=user_id,
            status=status,
            limit=limit,
            offset=offset,
        )
        return PaginatedResponse[WatchlistItemRead](
            items=[WatchlistItemRead(**row) for row in rows],
            total=total,
            limit=limit,
            offset=offset,
        )
