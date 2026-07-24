"""Request validation helpers backed by Pydantic models."""

from collections.abc import Callable
from functools import wraps
from typing import TypeVar

from flask import request
from pydantic import BaseModel

F = TypeVar('F', bound=Callable[..., object])


def parse_body(model: type[BaseModel]) -> Callable[[F], F]:
    """Validate JSON body with a Pydantic model and inject ``payload``.

    Args:
        model: Pydantic model class used for validation.

    Returns:
        Callable[[F], F]: Decorator for Flask view functions.
    """

    def decorator(view: F) -> F:
        @wraps(view)
        def wrapped(*args: object, **kwargs: object) -> object:
            data = request.get_json(silent=True)
            if data is None:
                data = {}
            payload = model.model_validate(data)
            return view(*args, payload=payload, **kwargs)

        return wrapped  # type: ignore[return-value]

    return decorator


def parse_args(model: type[BaseModel]) -> Callable[[F], F]:
    """Validate query string with a Pydantic model and inject ``query``.

    Args:
        model: Pydantic model class used for validation.

    Returns:
        Callable[[F], F]: Decorator for Flask view functions.
    """

    def decorator(view: F) -> F:
        @wraps(view)
        def wrapped(*args: object, **kwargs: object) -> object:
            payload = model.model_validate(request.args.to_dict())
            return view(*args, query=payload, **kwargs)

        return wrapped  # type: ignore[return-value]

    return decorator


def parse_form(model: type[BaseModel]) -> Callable[[F], F]:
    """Validate form fields with a Pydantic model and inject ``payload``.

    Args:
        model: Pydantic model class used for validation.

    Returns:
        Callable[[F], F]: Decorator for Flask view functions.
    """

    def decorator(view: F) -> F:
        @wraps(view)
        def wrapped(*args: object, **kwargs: object) -> object:
            data = request.form.to_dict()
            if 'is_active' not in data:
                data['is_active'] = 'false'
            payload = model.model_validate(data)
            return view(*args, payload=payload, **kwargs)

        return wrapped  # type: ignore[return-value]

    return decorator
