from fastapi import status


class AppError(Exception):
    """Base application error carrying HTTP status code and clear user message."""

    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST) -> None:
        self.detail = detail
        self.status_code = status_code
        super().__init__(detail)


class ConflictError(AppError):
    """Raised when a resource violates uniqueness or state conflict rules."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail=detail, status_code=status.HTTP_409_CONFLICT)


class AuthenticationError(AppError):
    """Raised when credentials or authentication tokens are invalid."""

    def __init__(self, detail: str = "Invalid authentication credentials") -> None:
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)


class ForbiddenError(AppError):
    """Raised when an authenticated user lacks permission for an action."""

    def __init__(self, detail: str = "Not authorized to perform this action") -> None:
        super().__init__(detail=detail, status_code=status.HTTP_403_FORBIDDEN)


class NotFoundError(AppError):
    """Raised when a requested entity does not exist."""

    def __init__(self, detail: str = "Resource not found") -> None:
        super().__init__(detail=detail, status_code=status.HTTP_404_NOT_FOUND)
