import uuid

import pytest
from sqlalchemy import func, select

from src.models import (
    Genre,
    Movie,
    MovieActor,
    MovieDirector,
    MovieGenre,
    Person,
    Rating,
    RatingHistory,
    UserMovieStatus,
)
from src.repositories.movie_repository import MovieRepository
from src.schemas.movie import MovieCreate
from src.services.movie_service import MovieService


def test_create_movie_with_relations_success(seeded_client, seeded_db_session):
    payload = {
        "title": "Tenet",
        "release_year": 2020,
        "duration_minutes": 150,
        "synopsis": "Armed with only one word, a protagonist fights for the survival of the world.",
        "poster_url": "https://example.com/tenet.jpg",
        "genre_ids": [1, 2, 4],
        "director_ids": [1],
        "actors": [{"person_id": 9, "role_name": "Guest Role"}],
    }

    response = seeded_client.post("/api/movies", json=payload)
    assert response.status_code == 201
    data = response.json()

    assert data["title"] == "Tenet"
    assert data["release_year"] == 2020
    assert data["version"] == 1
    assert {g["genre_id"] for g in data["genres"]} == {1, 2, 4}
    assert [d["full_name"] for d in data["directors"]] == ["Christopher Nolan"]
    assert len(data["actors"]) == 1
    assert data["actors"][0]["full_name"] == "Cillian Murphy"

    movie_id = uuid.UUID(data["movie_id"])
    assert seeded_db_session.scalar(select(Movie).where(Movie.movie_id == movie_id)) is not None


def test_create_movie_unknown_genre_returns_400_without_partial_insert(client, db_session):
    db_session.add(Genre(genre_id=1, name="Sci-Fi"))
    db_session.commit()

    response = client.post(
        "/api/movies",
        json={
            "title": "Ghost Movie",
            "release_year": 2024,
            "duration_minutes": 110,
            "genre_ids": [1, 999],
        },
    )
    assert response.status_code == 400
    assert "999" in response.json()["detail"]
    assert db_session.scalar(select(func.count(Movie.movie_id))) == 0
    assert db_session.scalar(select(func.count(MovieGenre.movie_id))) == 0


def test_create_movie_mid_transaction_failure_rolls_back(db_session, monkeypatch):
    db_session.add(Genre(genre_id=1, name="Drama"))
    db_session.add(Person(person_id=1, full_name="Christopher Nolan"))
    db_session.commit()

    def _boom(*_args, **_kwargs):
        raise RuntimeError("Simulated DB error during director attachment")

    monkeypatch.setattr(MovieRepository, "attach_directors", _boom)

    service = MovieService(db_session)
    with pytest.raises(RuntimeError, match="Simulated DB error"):
        service.create_movie_with_relations(
            MovieCreate(
                title="Uncommitted Film",
                release_year=2024,
                duration_minutes=125,
                genre_ids=[1],
                director_ids=[1],
            )
        )

    assert db_session.scalar(select(func.count(Movie.movie_id))) == 0
    assert db_session.scalar(select(func.count(MovieGenre.movie_id))) == 0
    assert db_session.scalar(select(func.count(MovieDirector.movie_id))) == 0


def test_hard_delete_movie_cascades_dependent_records(seeded_client, seeded_db_session):
    oppenheimer_id = "b56fc10b-58cc-4372-a567-0e02b2c3d483"
    oppenheimer_uuid = uuid.UUID(oppenheimer_id)

    assert (
        seeded_db_session.scalar(
            select(func.count(Rating.rating_id)).where(Rating.movie_id == oppenheimer_uuid)
        )
        > 0
    )

    delete_resp = seeded_client.delete(f"/api/movies/{oppenheimer_id}")
    assert delete_resp.status_code == 204

    second_delete = seeded_client.delete(f"/api/movies/{oppenheimer_id}")
    assert second_delete.status_code == 404

    seeded_db_session.expire_all()
    assert seeded_db_session.scalar(select(Movie).where(Movie.movie_id == oppenheimer_uuid)) is None
    assert seeded_db_session.scalar(select(func.count()).select_from(MovieGenre).where(MovieGenre.movie_id == oppenheimer_uuid)) == 0
    assert seeded_db_session.scalar(select(func.count()).select_from(MovieDirector).where(MovieDirector.movie_id == oppenheimer_uuid)) == 0
    assert seeded_db_session.scalar(select(func.count()).select_from(MovieActor).where(MovieActor.movie_id == oppenheimer_uuid)) == 0
    assert seeded_db_session.scalar(select(func.count(Rating.rating_id)).where(Rating.movie_id == oppenheimer_uuid)) == 0
    assert seeded_db_session.scalar(select(func.count(RatingHistory.history_id)).where(RatingHistory.movie_id == oppenheimer_uuid)) == 0
    assert seeded_db_session.scalar(select(func.count(UserMovieStatus.status_id)).where(UserMovieStatus.movie_id == oppenheimer_uuid)) == 0


def test_simple_selects_filter_search_and_by_person(seeded_client):
    # 1. Filter by genre & year range with pagination
    filter_resp = seeded_client.get(
        "/api/movies",
        params={
            "genre_name": "Sci-Fi",
            "year_from": 2015,
            "year_to": 2024,
            "sort_by": "release_year",
            "sort_order": "desc",
            "limit": 2,
            "offset": 0,
        },
    )
    assert filter_resp.status_code == 200
    body = filter_resp.json()
    assert body["total"] == 4
    assert [m["title"] for m in body["items"]] == ["Dune: Part Two", "Dune"]

    # Invalid year range returns 400
    bad_range = seeded_client.get("/api/movies", params={"year_from": 2025, "year_to": 2010})
    assert bad_range.status_code == 400

    # 2. Keyword search (ILIKE)
    search_resp = seeded_client.get("/api/movies/search", params={"q": "wormhole"})
    assert search_resp.status_code == 200
    assert [m["title"] for m in search_resp.json()["items"]] == ["Interstellar"]

    # 3. Movies by director and by actor
    dir_resp = seeded_client.get(
        "/api/movies/by-person",
        params={"person_name": "Christopher Nolan", "role_type": "director"},
    )
    assert dir_resp.status_code == 200
    assert {m["title"] for m in dir_resp.json()} == {
        "Oppenheimer",
        "Interstellar",
        "Inception",
        "The Dark Knight",
    }

    actor_resp = seeded_client.get(
        "/api/movies/by-person",
        params={"person_name": "Cillian Murphy", "role_type": "actor"},
    )
    assert actor_resp.status_code == 200
    assert {m["title"] for m in actor_resp.json()} == {
        "Oppenheimer",
        "Inception",
        "The Dark Knight",
    }
