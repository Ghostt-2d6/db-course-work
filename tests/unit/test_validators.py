import pytest

from src.core.exceptions import ValidationError
from src.core.security import hash_password, verify_password
from src.core.validators import (
    calculate_decade,
    classify_user_activity,
    validate_movie_business_rules,
    validate_score,
    validate_status_transition,
)
from src.models.status import WatchStatus


def test_validate_movie_business_rules_valid():
    validate_movie_business_rules(release_year=2023, duration_minutes=180, genre_ids=[1, 3])


@pytest.mark.parametrize(
    ("release_year", "duration_minutes", "genre_ids", "expected_msg"),
    [
        (1887, 90, [1], "1888"),
        (2020, 0, [1], "greater than 0"),
        (2020, -15, [1], "greater than 0"),
        (2020, 120, [], "at least one genre"),
    ],
)
def test_validate_movie_business_rules_invalid(
    release_year: int,
    duration_minutes: int,
    genre_ids: list[int],
    expected_msg: str,
):
    with pytest.raises(ValidationError, match=expected_msg):
        validate_movie_business_rules(release_year, duration_minutes, genre_ids)


@pytest.mark.parametrize("score", [1, 5, 10])
def test_validate_score_valid(score: int):
    validate_score(score)


@pytest.mark.parametrize("score", [0, -1, 11, 100])
def test_validate_score_invalid(score: int):
    with pytest.raises(ValidationError, match="between 1 and 10"):
        validate_score(score)


def test_validate_status_transition_valid():
    validate_status_transition(None, WatchStatus.WATCH_LATER, score=None)
    validate_status_transition(WatchStatus.WATCH_LATER, WatchStatus.WATCHED, score=9)
    validate_status_transition(WatchStatus.WATCHED, WatchStatus.WATCHED, score=8)


def test_validate_status_transition_rejects_score_for_watch_later():
    with pytest.raises(ValidationError, match="WATCHED"):
        validate_status_transition(None, WatchStatus.WATCH_LATER, score=8)


def test_validate_status_transition_rejects_noop_without_score():
    with pytest.raises(ValidationError, match="already marked"):
        validate_status_transition(WatchStatus.WATCH_LATER, WatchStatus.WATCH_LATER, score=None)


@pytest.mark.parametrize(
    ("ratings_count", "expected_tier"),
    [
        (0, "Casual"),
        (4, "Casual"),
        (5, "Active"),
        (9, "Active"),
        (10, "Cinephile"),
        (25, "Cinephile"),
    ],
)
def test_classify_user_activity(ratings_count: int, expected_tier: str):
    assert classify_user_activity(ratings_count) == expected_tier


def test_classify_user_activity_rejects_negative():
    with pytest.raises(ValidationError, match="negative"):
        classify_user_activity(-1)


@pytest.mark.parametrize(
    ("year", "decade"),
    [
        (1994, 1990),
        (2000, 2000),
        (2019, 2010),
        (2024, 2020),
    ],
)
def test_calculate_decade(year: int, decade: int):
    assert calculate_decade(year) == decade


def test_calculate_decade_rejects_pre_cinema_year():
    with pytest.raises(ValidationError, match="1888"):
        calculate_decade(1800)


def test_password_hashing_and_verification():
    raw = "StrongPass123!"
    hashed = hash_password(raw)
    assert hashed != raw
    assert verify_password(raw, hashed) is True
    assert verify_password("WrongPass!", hashed) is False
