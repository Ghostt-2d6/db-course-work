from src.core.exceptions import ValidationError
from src.models.status import WatchStatus

MIN_CINEMA_YEAR = 1888
MIN_SCORE = 1
MAX_SCORE = 10


def validate_movie_business_rules(
    release_year: int,
    duration_minutes: int,
    genre_ids: list[int],
) -> None:
    """Validate domain constraints for movie creation prior to database insert."""
    if release_year < MIN_CINEMA_YEAR:
        raise ValidationError(
            f"Release year must be {MIN_CINEMA_YEAR} or later (got {release_year})."
        )
    if duration_minutes <= 0:
        raise ValidationError(
            f"Duration must be greater than 0 minutes (got {duration_minutes})."
        )
    if not genre_ids:
        raise ValidationError("A movie must be assigned to at least one genre.")


def validate_score(score: int) -> None:
    """Validate that a movie rating score falls within the 1-10 scale."""
    if not (MIN_SCORE <= score <= MAX_SCORE):
        raise ValidationError(
            f"Rating score must be between {MIN_SCORE} and {MAX_SCORE} (got {score})."
        )


def validate_status_transition(
    current_status: WatchStatus | None,
    new_status: WatchStatus,
    score: int | None,
) -> None:
    """Validate watch status transitions and optional rating attachment."""
    if score is not None:
        validate_score(score)
        if new_status != WatchStatus.WATCHED:
            raise ValidationError(
                "A score can only be submitted when marking a movie as 'WATCHED'."
            )
    if current_status == new_status and score is None:
        raise ValidationError(
            f"Movie is already marked with status '{new_status.value}'."
        )


def classify_user_activity(ratings_count: int) -> str:
    """Classify user activity tier based on total submitted ratings."""
    if ratings_count < 0:
        raise ValidationError("Ratings count cannot be negative.")
    if ratings_count >= 10:
        return "Cinephile"
    if ratings_count >= 5:
        return "Active"
    return "Casual"


def calculate_decade(release_year: int) -> int:
    """Compute the starting year of the decade for a given release year."""
    if release_year < MIN_CINEMA_YEAR:
        raise ValidationError(
            f"Release year must be {MIN_CINEMA_YEAR} or later (got {release_year})."
        )
    return (release_year // 10) * 10
