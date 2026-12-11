from __future__ import annotations

import uuid
from typing import Literal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.core.exceptions import ConflictError, NotFoundError, ValidationError
from src.core.validators import validate_movie_business_rules
from src.models.movie import Movie
from src.repositories.movie_repository import MovieRepository
from src.schemas.common import PaginatedResponse
from src.schemas.genre import GenreRead
from src.schemas.movie import (
    MovieByPersonRead,
    MovieCreate,
    MovieDetailRead,
    MovieRead,
)
from src.schemas.person import MovieActorRead, PersonRead


class MovieService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = MovieRepository(db)

    @staticmethod
    def _to_detail_read(movie: Movie) -> MovieDetailRead:
        return MovieDetailRead(
            movie_id=movie.movie_id,
            title=movie.title,
            release_year=movie.release_year,
            duration_minutes=movie.duration_minutes,
            synopsis=movie.synopsis,
            poster_url=movie.poster_url,
            version=movie.version,
            created_at=movie.created_at,
            genres=[GenreRead.model_validate(g) for g in movie.genres],
            directors=[PersonRead.model_validate(d) for d in movie.directors],
            actors=[
                MovieActorRead(
                    person_id=credit.person_id,
                    full_name=credit.person.full_name,
                    role_name=credit.role_name,
                )
                for credit in movie.actor_credits
            ],
        )

    def create_movie_with_relations(self, payload: MovieCreate) -> MovieDetailRead:
        validate_movie_business_rules(
            release_year=payload.release_year,
            duration_minutes=payload.duration_minutes,
            genre_ids=payload.genre_ids,
        )

        requested_genres = set(payload.genre_ids)
        existing_genres = self.repo.get_existing_genre_ids(list(requested_genres))
        missing_genres = sorted(requested_genres - existing_genres)
        if missing_genres:
            raise ValidationError(f"Unknown genre_id(s): {missing_genres}.")

        actor_person_ids = [actor.person_id for actor in payload.actors]
        requested_persons = set(payload.director_ids) | set(actor_person_ids)
        if requested_persons:
            existing_persons = self.repo.get_existing_person_ids(list(requested_persons))
            missing_persons = sorted(requested_persons - existing_persons)
            if missing_persons:
                raise ValidationError(f"Unknown person_id(s): {missing_persons}.")

        try:
            movie = self.repo.create_movie(
                title=payload.title,
                release_year=payload.release_year,
                duration_minutes=payload.duration_minutes,
                synopsis=payload.synopsis,
                poster_url=payload.poster_url,
            )
            self.repo.attach_genres(movie.movie_id, payload.genre_ids)
            if payload.director_ids:
                self.repo.attach_directors(movie.movie_id, payload.director_ids)
            if payload.actors:
                self.repo.attach_actors(
                    movie.movie_id,
                    [(a.person_id, a.role_name) for a in payload.actors],
                )
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(f"Database constraint violation while creating movie: {exc.orig}") from exc
        except Exception:
            self.db.rollback()
            raise

        created = self.repo.get_by_id(movie.movie_id)
        if created is None:
            raise NotFoundError("Created movie could not be reloaded.")
        return self._to_detail_read(created)

    def get_movie_detail(self, movie_id: uuid.UUID) -> MovieDetailRead:
        movie = self.repo.get_by_id(movie_id)
        if movie is None:
            raise NotFoundError(f"Movie '{movie_id}' not found.")
        return self._to_detail_read(movie)

    def hard_delete_movie(self, movie_id: uuid.UUID) -> None:
        try:
            deleted = self.repo.delete_movie(movie_id)
            if not deleted:
                self.db.rollback()
                raise NotFoundError(f"Movie '{movie_id}' not found.")
            self.db.commit()
        except NotFoundError:
            raise
        except Exception:
            self.db.rollback()
            raise

    def filter_movies(
        self,
        genre_id: int | None = None,
        genre_name: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        sort_by: Literal["release_year", "title", "duration_minutes"] = "release_year",
        sort_order: Literal["asc", "desc"] = "desc",
        limit: int = 20,
        offset: int = 0,
    ) -> PaginatedResponse[MovieRead]:
        if year_from is not None and year_to is not None and year_from > year_to:
            raise ValidationError("year_from cannot be greater than year_to.")

        items, total = self.repo.filter_movies(
            genre_id=genre_id,
            genre_name=genre_name,
            year_from=year_from,
            year_to=year_to,
            sort_by=sort_by,
            sort_order=sort_order,
            limit=limit,
            offset=offset,
        )
        return PaginatedResponse[MovieRead](
            items=[MovieRead.model_validate(m) for m in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    def search_movies(
        self,
        query: str,
        limit: int = 20,
        offset: int = 0,
    ) -> PaginatedResponse[MovieRead]:
        if not query or not query.strip():
            raise ValidationError("Search query cannot be empty.")

        items, total = self.repo.search_movies(query=query, limit=limit, offset=offset)
        return PaginatedResponse[MovieRead](
            items=[MovieRead.model_validate(m) for m in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    def get_movies_by_person(
        self,
        person_name: str,
        role_type: Literal["director", "actor"] = "director",
    ) -> list[MovieByPersonRead]:
        if not person_name or not person_name.strip():
            raise ValidationError("Person name cannot be empty.")

        rows = self.repo.get_movies_by_person(person_name=person_name, role_type=role_type)
        return [MovieByPersonRead(**row) for row in rows]
