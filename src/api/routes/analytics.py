from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.analytics import (
    DirectorEraStatsItem,
    TopMovieByGenreItem,
    UserActivitySegmentItem,
)
from src.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get(
    "/top-movies-by-genre",
    response_model=list[TopMovieByGenreItem],
    summary="Top-N highest-rated movies in each genre (CTE + HAVING + DENSE_RANK)",
)
def get_top_movies_by_genre(
    min_votes: int = Query(default=2, ge=1),
    top_n: int = Query(default=3, ge=1, le=20),
    db: Session = Depends(get_db),
) -> list[TopMovieByGenreItem]:
    return AnalyticsService(db).get_top_movies_by_genre(
        min_votes=min_votes,
        top_n=top_n,
    )


@router.get(
    "/user-activity-segments",
    response_model=list[UserActivitySegmentItem],
    summary="User activity segmentation and platform average deviation (CTE + AVG OVER)",
)
def get_user_activity_segments(
    min_ratings: int = Query(default=1, ge=1),
    db: Session = Depends(get_db),
) -> list[UserActivitySegmentItem]:
    return AnalyticsService(db).get_user_activity_segments(min_ratings=min_ratings)


@router.get(
    "/director-eras",
    response_model=list[DirectorEraStatsItem],
    summary="Director rankings and rating dynamics by release decade (4 JOINs + RANK OVER)",
)
def get_director_era_stats(
    min_ratings: int = Query(default=2, ge=1),
    db: Session = Depends(get_db),
) -> list[DirectorEraStatsItem]:
    return AnalyticsService(db).get_director_era_stats(min_ratings=min_ratings)
