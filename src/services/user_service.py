from __future__ import annotations

import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.core.exceptions import ConflictError, NotFoundError, ValidationError
from src.core.security import hash_password
from src.models.status import WatchStatus
from src.repositories.movie_repository import MovieRepository
from src.repositories.status_repository import StatusRepository
from src.repositories.user_repository import UserRepository
from src.schemas.common import PaginatedResponse
from src.schemas.user import UserCreate, UserDetailRead, UserRead, WatchlistItemRead


class UserService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.user_repo = UserRepository(db)
        self.movie_repo = MovieRepository(db)
        self.status_repo = StatusRepository(db)

    def register_user_with_watchlist(self, payload: UserCreate) -> UserDetailRead:
        existing = self.user_repo.get_by_username_or_email(
            username=payload.username,
            email=str(payload.email),
        )
        if existing is not None:
            raise ConflictError("A user with this username or email already exists.")

        unique_movie_ids = list(dict.fromkeys(payload.initial_watchlist_movie_ids))
        if unique_movie_ids:
            existing_movie_ids = self.movie_repo.get_existing_movie_ids(unique_movie_ids)
            missing_movies = [str(mid) for mid in unique_movie_ids if mid not in existing_movie_ids]
            if missing_movies:
                raise ValidationError(f"Unknown movie_id(s) for initial watchlist: {missing_movies}.")

        password_hash = hash_password(payload.password)

        try:
            user = self.user_repo.create_user(
                username=payload.username,
                email=str(payload.email),
                password_hash=password_hash,
            )
            for movie_id in unique_movie_ids:
                self.status_repo.create_status(
                    user_id=user.user_id,
                    movie_id=movie_id,
                    status=WatchStatus.WATCH_LATER,
                )
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(f"User registration conflict: {exc.orig}") from exc
        except Exception:
            self.db.rollback()
            raise

        watchlist_rows, _ = self.status_repo.get_user_watchlist(
            user_id=user.user_id,
            status=WatchStatus.WATCH_LATER,
            limit=max(len(unique_movie_ids), 20),
            offset=0,
        )
        return UserDetailRead(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
            created_at=user.created_at,
            initial_watchlist=[WatchlistItemRead(**row) for row in watchlist_rows],
        )

    def get_active_user(self, user_id: uuid.UUID) -> UserRead:
        user = self.user_repo.get_active_by_id(user_id)
        if user is None:
            raise NotFoundError(f"Active user '{user_id}' not found.")
        return UserRead.model_validate(user)

    def list_active_users(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> PaginatedResponse[UserRead]:
        users, total = self.user_repo.list_active_users(limit=limit, offset=offset)
        return PaginatedResponse[UserRead](
            items=[UserRead.model_validate(u) for u in users],
            total=total,
            limit=limit,
            offset=offset,
        )

    def soft_delete_user(self, user_id: uuid.UUID) -> None:
        try:
            deleted = self.user_repo.soft_delete_user(user_id)
            if not deleted:
                self.db.rollback()
                raise NotFoundError(f"Active user '{user_id}' not found or already deleted.")
            self.db.commit()
        except NotFoundError:
            raise
        except Exception:
            self.db.rollback()
            raise
