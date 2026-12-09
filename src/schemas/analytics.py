import uuid

from pydantic import BaseModel


class TopMovieByGenreItem(BaseModel):
    genre_name: str
    movie_id: uuid.UUID
    title: str
    release_year: int
    votes_count: int
    avg_score: float
    genre_rank: int


class UserActivitySegmentItem(BaseModel):
    user_id: uuid.UUID
    username: str
    ratings_count: int
    watched_count: int
    watch_later_count: int
    avg_score: float
    min_score: int
    max_score: int
    platform_avg_score: float
    score_diff_from_platform: float
    activity_tier: str


class DirectorEraStatsItem(BaseModel):
    director_id: int
    director_name: str
    release_decade: int
    movies_count: int
    total_ratings: int
    avg_score: float
    era_rank: int
