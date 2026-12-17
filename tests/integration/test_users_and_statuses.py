import uuid

from sqlalchemy import func, select

from src.core.security import verify_password
from src.models import Rating, User, UserMovieStatus


def test_register_user_with_initial_watchlist_success(seeded_client, seeded_db_session):
    oppenheimer_id = "b56fc10b-58cc-4372-a567-0e02b2c3d483"
    inception_id = "22222222-2222-4222-8222-222222222201"

    response = seeded_client.post(
        "/api/users",
        json={
            "username": "new_cinephile",
            "email": "new_cinephile@example.com",
            "password": "MyPassword123!",
            "initial_watchlist_movie_ids": [oppenheimer_id, inception_id],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "new_cinephile"
    assert len(data["initial_watchlist"]) == 2
    assert all(item["status"] == "WATCH_LATER" for item in data["initial_watchlist"])

    user_row = seeded_db_session.scalar(
        select(User).where(User.user_id == uuid.UUID(data["user_id"]))
    )
    assert user_row is not None
    assert verify_password("MyPassword123!", user_row.password_hash) is True


def test_register_user_rolls_back_on_invalid_movie_id(seeded_client, seeded_db_session):
    users_before = seeded_db_session.scalar(select(func.count(User.user_id)))
    response = seeded_client.post(
        "/api/users",
        json={
            "username": "should_rollback",
            "email": "rollback@example.com",
            "password": "MyPassword123!",
            "initial_watchlist_movie_ids": [str(uuid.uuid4())],
        },
    )
    assert response.status_code == 400
    users_after = seeded_db_session.scalar(select(func.count(User.user_id)))
    assert users_after == users_before


def test_register_user_duplicate_conflict(seeded_client):
    response = seeded_client.post(
        "/api/users",
        json={
            "username": "serhii_cinema",
            "email": "unique_other@example.com",
            "password": "MyPassword123!",
        },
    )
    assert response.status_code == 409


def test_soft_delete_user_hides_from_queries_but_preserves_ratings(
    seeded_client,
    seeded_db_session,
):
    serhii_id = "e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55"
    serhii_uuid = uuid.UUID(serhii_id)

    ratings_before = seeded_db_session.scalar(
        select(func.count(Rating.rating_id)).where(Rating.user_id == serhii_uuid)
    )
    assert ratings_before == 12

    delete_resp = seeded_client.delete(f"/api/users/{serhii_id}")
    assert delete_resp.status_code == 204

    # Repeat soft delete must return 404
    assert seeded_client.delete(f"/api/users/{serhii_id}").status_code == 404
    # Regular GET must filter out deleted user
    assert seeded_client.get(f"/api/users/{serhii_id}").status_code == 404

    active_users = seeded_client.get("/api/users").json()
    assert serhii_id not in {u["user_id"] for u in active_users["items"]}

    # Historical ratings remain intact in the database
    seeded_db_session.expire_all()
    ratings_after = seeded_db_session.scalar(
        select(func.count(Rating.rating_id)).where(Rating.user_id == serhii_uuid)
    )
    assert ratings_after == ratings_before


def test_update_watch_status_pessimistic_lock_with_rating(
    seeded_client,
    seeded_db_session,
):
    serhii_id = "e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55"
    wolf_movie_id = "22222222-2222-4222-8222-222222222210"  # currently WATCH_LATER for serhii

    # Verify initial WATCH_LATER list includes The Wolf of Wall Street
    wl_resp = seeded_client.get(
        f"/api/users/{serhii_id}/statuses",
        params={"status": "WATCH_LATER"},
    )
    assert wl_resp.status_code == 200
    assert wolf_movie_id in {item["movie_id"] for item in wl_resp.json()["items"]}

    # Submitting a score with WATCH_LATER must fail with 400
    bad_resp = seeded_client.patch(
        f"/api/users/{serhii_id}/statuses/{wolf_movie_id}",
        json={"status": "WATCH_LATER", "score": 8},
    )
    assert bad_resp.status_code == 400

    # Transition WATCH_LATER -> WATCHED and submit rating in a single transaction
    patch_resp = seeded_client.patch(
        f"/api/users/{serhii_id}/statuses/{wolf_movie_id}",
        json={"status": "WATCHED", "score": 9, "review_text": "Wild performance by DiCaprio."},
    )
    assert patch_resp.status_code == 200
    data = patch_resp.json()
    assert data["movie_status"]["status"] == "WATCHED"
    assert data["rating"]["score"] == 9

    seeded_db_session.expire_all()
    status_row = seeded_db_session.scalar(
        select(UserMovieStatus).where(
            UserMovieStatus.user_id == uuid.UUID(serhii_id),
            UserMovieStatus.movie_id == uuid.UUID(wolf_movie_id),
        )
    )
    assert status_row is not None
    assert status_row.status == "WATCHED"
