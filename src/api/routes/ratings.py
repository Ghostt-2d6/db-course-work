from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.common import PaginatedResponse
from src.schemas.rating import (
    RatingCreate,
    RatingHistoryRead,
    RatingRead,
    RatingUpdate,
    RatingWithDetailsRead,
)
from src.services.rating_service import RatingService

router = APIRouter(prefix="/ratings", tags=["Ratings"])


@router.post(
    "",
    response_model=RatingRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new movie rating",
)
def create_rating(
    payload: RatingCreate,
    db: Session = Depends(get_db),
) -> RatingRead:
    return RatingService(db).create_rating(payload)


@router.get(
    "",
    response_model=PaginatedResponse[RatingWithDetailsRead],
    summary="List ratings from active users with optional minimum score filter (e.g. 9-10)",
)
def list_ratings(
    min_score: int = Query(default=1, ge=1, le=10),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> PaginatedResponse[RatingWithDetailsRead]:
    return RatingService(db).get_user_ratings(
        user_id=None,
        min_score=min_score,
        limit=limit,
        offset=offset,
    )


@router.put(
    "/{rating_id}",
    response_model=RatingRead,
    summary="Update a rating with optimistic locking and audit log in rating_history",
)
def update_rating(
    rating_id: int,
    payload: RatingUpdate,
    db: Session = Depends(get_db),
) -> RatingRead:
    return RatingService(db).update_rating(rating_id=rating_id, payload=payload)


@router.get(
    "/{rating_id}/history",
    response_model=list[RatingHistoryRead],
    summary="Retrieve audit history of score changes for a rating",
)
def get_rating_history(
    rating_id: int,
    db: Session = Depends(get_db),
) -> list[RatingHistoryRead]:
    return RatingService(db).get_rating_history(rating_id=rating_id)
