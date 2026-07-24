"""Domain and HTTP error types for the Flask API."""


class AppError(Exception):
    """Base application error mapped to an HTTP status code.

    Attributes:
        message: Human-readable error detail.
        status_code: HTTP status code to return.
    """

    def __init__(self, message: str, status_code: int) -> None:
        """Initialize the error.

        Args:
            message: Error detail shown to the client.
            status_code: HTTP status associated with the error.
        """
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(AppError):
    """Resource was not found."""

    def __init__(self, message: str = 'Not found') -> None:
        """Create a 404 error.

        Args:
            message: Optional detail message.
        """
        super().__init__(message, 404)


class ConflictError(AppError):
    """Request conflicts with current state (e.g. duplicate SKU)."""

    def __init__(self, message: str = 'Conflict') -> None:
        """Create a 409 error.

        Args:
            message: Optional detail message.
        """
        super().__init__(message, 409)


class BadRequestError(AppError):
    """Client sent an invalid request."""

    def __init__(self, message: str = 'Bad request') -> None:
        """Create a 400 error.

        Args:
            message: Optional detail message.
        """
        super().__init__(message, 400)


class UnauthorizedError(AppError):
    """Authentication failed or API key is missing."""

    def __init__(self, message: str = 'Unauthorized') -> None:
        """Create a 401 error.

        Args:
            message: Optional detail message.
        """
        super().__init__(message, 401)


class UnsupportedMediaError(AppError):
    """Uploaded media type is not allowed."""

    def __init__(self, message: str = 'Unsupported media type') -> None:
        """Create a 415 error.

        Args:
            message: Optional detail message.
        """
        super().__init__(message, 415)
