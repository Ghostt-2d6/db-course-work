from __future__ import annotations

import uuid
from typing import Literal

from sqlalchemy import asc, delete, desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from src.models.genre import Genre
from src.models.movie import Movie, MovieActor, MovieDirector, MovieGenre
from src.models.person import Person


class MovieRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, movie_id: uuid.UUID) -> Movie | None:
        stmt = (
            select(Movie)
            .where(Movie.movie_id == movie_id)
            .options(
                selectinload(Movie.genres),
                selectinload(Movie.directors),
                selectinload(Movie.actor_credits).selectinload(MovieActor.person),
            )
        )
        return self.db.scalar(stmt)

    def get_existing_genre_ids(self, genre_ids: list[int]) -> set[int]:
        if not genre_ids:
            return set()
        stmt = select(Genre.genre_id).where(Genre.genre_id.in_(genre_ids))
        return set(self.db.scalars(stmt).all())

    def get_existing_person_ids(self, person_ids: list[int]) -> set[int]:
        if not person_ids:
            return set()
        stmt = select(Person.person_id).where(Person.person_id.in_(person_ids))
        return set(self.db.scalars(stmt).all())

    def get_existing_movie_ids(self, movie_ids: list[uuid.UUID]) -> set[uuid.UUID]:
        if not movie_ids:
            return set()
        stmt = select(Movie.movie_id).where(Movie.movie_id.in_(movie_ids))
        return set(self.db.scalars(stmt).all())

    def create_movie(
        self,
        title: str,
        release_year: int,
        duration_minutes: int,
        synopsis: str | None = None,
        poster_url: str | None = None,
    ) -> Movie:
        movie = Movie(
            title=title,
            release_year=release_year,
            duration_minutes=duration_minutes,
            synopsis=synopsis,
            poster_url=poster_url,
        )
        self.db.add(movie)
        self.db.flush()
        return movie

    def attach_genres(self, movie_id: uuid.UUID, genre_ids: list[int]) -> None:
        for genre_id in dict.fromkeys(genre_ids):
            self.db.add(MovieGenre(movie_id=movie_id, genre_id=genre_id))
        self.db.flush()

    def attach_directors(self, movie_id: uuid.UUID, director_ids: list[int]) -> None:
        for person_id in dict.fromkeys(director_ids):
            self.db.add(MovieDirector(movie_id=movie_id, person_id=person_id))
        self.db.flush()

    def attach_actors(
        self,
        movie_id: uuid.UUID,
        actors: list[tuple[int, str | None]],
    ) -> None:
        seen: set[int] = set()
        for person_id, role_name in actors:
            if person_id in seen:
                continue
            seen.add(person_id)
            self.db.add(
                MovieActor(movie_id=movie_id, person_id=person_id, role_name=role_name)
            )
        self.db.flush()

    def delete_movie(self, movie_id: uuid.UUID) -> bool:
        stmt = delete(Movie).where(Movie.movie_id == movie_id)
        result = self.db.execute(stmt)
        return (result.rowcount or 0) > 0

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
    ) -> tuple[list[Movie], int]:
        base_stmt = select(Movie)

        if genre_id is not None or genre_name is not None:
            base_stmt = base_stmt.join(MovieGenre, Movie.movie_id == MovieGenre.movie_id).join(
                Genre, MovieGenre.genre_id == Genre.genre_id
            )
            if genre_id is not None:
                base_stmt = base_stmt.where(Genre.genre_id == genre_id)
            if genre_name is not None:
                base_stmt = base_stmt.where(Genre.name.ilike(genre_name))

        if year_from is not None:
            base_stmt = base_stmt.where(Movie.release_year >= year_from)
        if year_to is not None:
            base_stmt = base_stmt.where(Movie.release_year <= year_to)

        base_stmt = base_stmt.distinct()

        count_stmt = select(func.count()).select_from(base_stmt.subquery())
        total = int(self.db.scalar(count_stmt) or 0)

        sort_column = {
            "release_year": Movie.release_year,
            "title": Movie.title,
            "duration_minutes": Movie.duration_minutes,
        }[sort_by]
        order_fn = asc if sort_order == "asc" else desc

        items_stmt = (
            base_stmt.order_by(order_fn(sort_column), asc(Movie.title))
            .limit(limit)
            .offset(offset)
        )
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def search_movies(
        self,
        query: str,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Movie], int]:
        pattern = f"%{query.strip()}%"
        base_stmt = select(Movie).where(
            or_(
                Movie.title.ilike(pattern),
                Movie.synopsis.ilike(pattern),
            )
        )
        count_stmt = select(func.count()).select_from(base_stmt.subquery())
        total = int(self.db.scalar(count_stmt) or 0)

        items_stmt = (
            base_stmt.order_by(desc(Movie.release_year), asc(Movie.title))
            .limit(limit)
            .offset(offset)
        )
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def get_movies_by_person(
        self,
        person_name: str,
        role_type: Literal["director", "actor"] = "director",
    ) -> list[dict]:
        pattern = f"%{person_name.strip()}%"
        if role_type == "director":
            stmt = (
                select(
                    Movie.movie_id,
                    Movie.title,
                    Movie.release_year,
                    Movie.duration_minutes,
                    Person.full_name.label("person_name"),
                )
                .join(MovieDirector, Movie.movie_id == MovieDirector.movie_id)
                .join(Person, MovieDirector.person_id == Person.person_id)
                .where(Person.full_name.ilike(pattern))
                .order_by(desc(Movie.release_year), asc(Movie.title))
            )
            rows = self.db.execute(stmt).mappings().all()
            return [
                {**dict(row), "credit_type": "director", "role_name": None}
                for row in rows
            ]

        stmt = (
            select(
                Movie.movie_id,
                Movie.title,
                Movie.release_year,
                Movie.duration_minutes,
                Person.full_name.label("person_name"),
                MovieActor.role_name,
            )
            .join(MovieActor, Movie.movie_id == MovieActor.movie_id)
            .join(Person, MovieActor.person_id == Person.person_id)
            .where(Person.full_name.ilike(pattern))
            .order_by(desc(Movie.release_year), asc(Movie.title))
        )
        rows = self.db.execute(stmt).mappings().all()
        return [{**dict(row), "credit_type": "actor"} for row in rows]
