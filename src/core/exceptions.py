class AppError(Exception):
    """Base application error."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    """Raised when a requested resource does not exist or is soft-deleted."""


class ValidationError(AppError):
    """Raised when domain or business validation rules fail."""


class ConflictError(AppError):
    """Raised on uniqueness violations or optimistic locking version conflicts."""
