from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import func, select

from src.core.exceptions import ConflictError
from src.models import Rating, RatingHistory
from src.schemas.rating import RatingUpdate
from src.services.rating_service import RatingService


def test_create_and_list_high_ratings(seeded_client):
    serhii_id = "e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55"
    spirited_away_id = "22222222-2222-4222-8222-222222222211"

    create_resp = seeded_client.post(
        "/api/ratings",
        json={
            "user_id": serhii_id,
            "movie_id": spirited_away_id,
            "score": 10,
            "review_text": "Masterpiece of hand-drawn animation.",
        },
    )
    assert create_resp.status_code == 201
    assert create_resp.json()["version"] == 1

    # Duplicate rating for same (user, movie) returns 409
    dup_resp = seeded_client.post(
        "/api/ratings",
        json={
            "user_id": serhii_id,
            "movie_id": spirited_away_id,
            "score": 8,
        },
    )
    assert dup_resp.status_code == 409

    # Simple SELECT: user ratings with score >= 9
    high_resp = seeded_client.get(f"/api/users/{serhii_id}/ratings", params={"min_score": 9})
    assert high_resp.status_code == 200
    items = high_resp.json()["items"]
    assert len(items) > 0
    assert all(item["score"] >= 9 for item in items)


def test_update_rating_optimistic_locking_and_history(seeded_client, seeded_db_session):
    rating = seeded_db_session.scalar(select(Rating).where(Rating.version == 1))
    assert rating is not None
    rating_id = rating.rating_id
    original_score = rating.score
    new_score = 10 if original_score < 10 else 8

    # First update with matching expected_version=1 succeeds
    first_resp = seeded_client.put(
        f"/api/ratings/{rating_id}",
        json={
            "score": new_score,
            "review_text": "Updated after rewatch.",
            "expected_version": 1,
        },
    )
    assert first_resp.status_code == 200
    assert first_resp.json()["version"] == 2
    assert first_resp.json()["score"] == new_score

    # Stale update with expected_version=1 fails with 409 Conflict
    stale_resp = seeded_client.put(
        f"/api/ratings/{rating_id}",
        json={
            "score": 5,
            "review_text": "Stale overwrite attempt.",
            "expected_version": 1,
        },
    )
    assert stale_resp.status_code == 409

    # Audit history recorded exactly one change (original_score -> new_score)
    history_resp = seeded_client.get(f"/api/ratings/{rating_id}/history")
    assert history_resp.status_code == 200
    history = history_resp.json()
    assert len(history) == 1
    assert history[0]["old_score"] == original_score
    assert history[0]["new_score"] == new_score


def test_concurrent_rating_updates_race_condition(
    seeded_db_session,
    test_session_factory,
):
    """Simulate two concurrent writers attempting to update the same rating version."""
    target = seeded_db_session.scalar(select(Rating).where(Rating.version == 1))
    assert target is not None
    rating_id = target.rating_id
    original_score = target.score
    score_a = 10 if original_score != 10 else 7
    score_b = 6 if original_score != 6 else 5

    def _worker(new_score: int) -> str:
        session = test_session_factory()
        try:
            service = RatingService(session)
            service.update_rating(
                rating_id,
                RatingUpdate(
                    score=new_score,
                    review_text=f"Concurrent update to {new_score}",
                    expected_version=1,
                ),
            )
            return "updated"
        except ConflictError:
            return "conflict"
        finally:
            session.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(_worker, [score_a, score_b]))

    assert sorted(results) == ["conflict", "updated"]

    seeded_db_session.expire_all()
    final_rating = seeded_db_session.scalar(select(Rating).where(Rating.rating_id == rating_id))
    assert final_rating is not None
    assert final_rating.version == 2
    assert final_rating.score in {score_a, score_b}

    history_count = seeded_db_session.scalar(
        select(func.count(RatingHistory.history_id)).where(RatingHistory.rating_id == rating_id)
    )
    assert history_count == 1
