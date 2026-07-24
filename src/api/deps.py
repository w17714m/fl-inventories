"""Auth and session helpers for Flask blueprints."""

from collections.abc import Callable
from functools import wraps
from typing import TypeVar

from flask import request

from api.errors import UnauthorizedError
from core.config import settings

F = TypeVar('F', bound=Callable[..., object])


def require_api_key(view: F) -> F:
    """Require a valid ``X-API-Key`` header matching settings.

    Args:
        view: Flask view function to protect.

    Returns:
        F: Wrapped view that enforces API key authentication.

    Raises:
        UnauthorizedError: When the key is missing or invalid.
    """

    @wraps(view)
    def wrapped(*args: object, **kwargs: object) -> object:
        key = request.headers.get('X-API-Key')
        if key is None or key != settings.api_key:
            raise UnauthorizedError('Invalid or missing API key')
        return view(*args, **kwargs)

    return wrapped  # type: ignore[return-value]


def read_session_id() -> str | None:
    """Read the configured session cookie value.

    Returns:
        str | None: Session id when present, otherwise None.
    """
    return request.cookies.get(settings.session_cookie_name)
