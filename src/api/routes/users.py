import uuid

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.models.status import WatchStatus
from src.schemas.common import PaginatedResponse
from src.schemas.rating import RatingWithDetailsRead
from src.schemas.status import StatusUpdateRequest, StatusUpdateResponse
from src.schemas.user import UserCreate, UserDetailRead, UserRead, WatchlistItemRead
from src.services.rating_service import RatingService
from src.services.status_service import StatusService
from src.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users & Watchlists"])


@router.post(
    "",
    response_model=UserDetailRead,
    status_code=status.HTTP_201_CREATED,
    summary="Register a user with an optional initial WATCH_LATER list in one transaction",
)
def register_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
) -> UserDetailRead:
    return UserService(db).register_user_with_watchlist(payload)


@router.get(
    "",
    response_model=PaginatedResponse[UserRead],
    summary="List active (non-deleted) users",
)
def list_users(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> PaginatedResponse[UserRead]:
    return UserService(db).list_active_users(limit=limit, offset=offset)


@router.get(
    "/{user_id}",
    response_model=UserRead,
    summary="Get an active user by ID",
)
def get_user(
    user_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> UserRead:
    return UserService(db).get_active_user(user_id)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Soft-delete a user while preserving historical ratings",
)
def soft_delete_user(
    user_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> Response:
    UserService(db).soft_delete_user(user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/{user_id}/statuses",
    response_model=PaginatedResponse[WatchlistItemRead],
    summary="Get a user's WATCH_LATER or WATCHED movie list",
)
def get_user_watchlist(
    user_id: uuid.UUID,
    status_filter: WatchStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> PaginatedResponse[WatchlistItemRead]:
    return StatusService(db).get_user_watchlist(
        user_id=user_id,
        status=status_filter,
        limit=limit,
        offset=offset,
    )


@router.patch(
    "/{user_id}/statuses/{movie_id}",
    response_model=StatusUpdateResponse,
    summary="Update watch status using SELECT ... FOR UPDATE with optional rating",
)
def update_watch_status(
    user_id: uuid.UUID,
    movie_id: uuid.UUID,
    payload: StatusUpdateRequest,
    db: Session = Depends(get_db),
) -> StatusUpdateResponse:
    return StatusService(db).update_watch_status(
        user_id=user_id,
        movie_id=movie_id,
        payload=payload,
    )


@router.get(
    "/{user_id}/ratings",
    response_model=PaginatedResponse[RatingWithDetailsRead],
    summary="Get ratings submitted by a specific user with optional minimum score filter",
)
def get_user_ratings(
    user_id: uuid.UUID,
    min_score: int = Query(default=1, ge=1, le=10),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> PaginatedResponse[RatingWithDetailsRead]:
    return RatingService(db).get_user_ratings(
        user_id=user_id,
        min_score=min_score,
        limit=limit,
        offset=offset,
    )
