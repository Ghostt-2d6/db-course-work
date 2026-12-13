from __future__ import annotations

from sqlalchemy.orm import Session

from src.core.exceptions import ValidationError
from src.repositories.analytics_repository import AnalyticsRepository
from src.schemas.analytics import (
    DirectorEraStatsItem,
    TopMovieByGenreItem,
    UserActivitySegmentItem,
)


class AnalyticsService:
    def __init__(self, db: Session) -> None:
        self.repo = AnalyticsRepository(db)

    def get_top_movies_by_genre(
        self,
        min_votes: int = 2,
        top_n: int = 3,
    ) -> list[TopMovieByGenreItem]:
        if min_votes < 1:
            raise ValidationError("min_votes must be at least 1.")
        if not (1 <= top_n <= 20):
            raise ValidationError("top_n must be between 1 and 20.")

        rows = self.repo.get_top_movies_by_genre(min_votes=min_votes, top_n=top_n)
        return [TopMovieByGenreItem(**row) for row in rows]

    def get_user_activity_segments(
        self,
        min_ratings: int = 1,
    ) -> list[UserActivitySegmentItem]:
        if min_ratings < 1:
            raise ValidationError("min_ratings must be at least 1.")

        rows = self.repo.get_user_activity_segments(min_ratings=min_ratings)
        return [UserActivitySegmentItem(**row) for row in rows]

    def get_director_era_stats(
        self,
        min_ratings: int = 2,
    ) -> list[DirectorEraStatsItem]:
        if min_ratings < 1:
            raise ValidationError("min_ratings must be at least 1.")

        rows = self.repo.get_director_era_stats(min_ratings=min_ratings)
        return [DirectorEraStatsItem(**row) for row in rows]
