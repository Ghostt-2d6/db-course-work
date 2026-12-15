import uuid
from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.common import PaginatedResponse
from src.schemas.movie import (
    MovieByPersonRead,
    MovieCreate,
    MovieDetailRead,
    MovieRead,
)
from src.services.movie_service import MovieService

router = APIRouter(prefix="/movies", tags=["Movies"])


@router.post(
    "",
    response_model=MovieDetailRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a movie with genres, directors, and actors in one transaction",
)
def create_movie(
    payload: MovieCreate,
    db: Session = Depends(get_db),
) -> MovieDetailRead:
    return MovieService(db).create_movie_with_relations(payload)


@router.get(
    "",
    response_model=PaginatedResponse[MovieRead],
    summary="Filter movies by genre and release year range with sorting and pagination",
)
def filter_movies(
    genre_id: int | None = Query(default=None, ge=1),
    genre_name: str | None = Query(default=None, min_length=1),
    year_from: int | None = Query(default=None, ge=1888),
    year_to: int | None = Query(default=None, ge=1888),
    sort_by: Literal["release_year", "title", "duration_minutes"] = Query(
        default="release_year"
    ),
    sort_order: Literal["asc", "desc"] = Query(default="desc"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> PaginatedResponse[MovieRead]:
    return MovieService(db).filter_movies(
        genre_id=genre_id,
        genre_name=genre_name,
        year_from=year_from,
        year_to=year_to,
        sort_by=sort_by,
        sort_order=sort_order,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/search",
    response_model=PaginatedResponse[MovieRead],
    summary="Search movies by keyword in title or synopsis (case-insensitive)",
)
def search_movies(
    q: str = Query(..., min_length=1, description="Keyword to search in title or synopsis"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> PaginatedResponse[MovieRead]:
    return MovieService(db).search_movies(query=q, limit=limit, offset=offset)


@router.get(
    "/by-person",
    response_model=list[MovieByPersonRead],
    summary="List movies by director or actor name",
)
def get_movies_by_person(
    person_name: str = Query(..., min_length=1, description="Full or partial person name"),
    role_type: Literal["director", "actor"] = Query(default="director"),
    db: Session = Depends(get_db),
) -> list[MovieByPersonRead]:
    return MovieService(db).get_movies_by_person(
        person_name=person_name,
        role_type=role_type,
    )


@router.get(
    "/{movie_id}",
    response_model=MovieDetailRead,
    summary="Get movie details including genres, directors, and cast",
)
def get_movie_detail(
    movie_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> MovieDetailRead:
    return MovieService(db).get_movie_detail(movie_id)


@router.delete(
    "/{movie_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Hard-delete a movie and cascade-delete dependent records",
)
def delete_movie(
    movie_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> Response:
    MovieService(db).hard_delete_movie(movie_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
