"""Flask error handlers for domain and validation failures."""

from flask import Flask, jsonify, request
from pydantic import ValidationError

from api.errors import AppError


def _error_payload(
    *,
    status_code: int,
    message: str,
    detail: object,
) -> dict[str, object]:
    """Build the standard JSON error envelope.

    Args:
        status_code: HTTP status code.
        message: Short error summary.
        detail: Structured or string detail.

    Returns:
        dict[str, object]: JSON-serializable error body.
    """
    return {
        'error': True,
        'status_code': status_code,
        'message': message,
        'detail': detail,
        'path': request.path,
    }


def register_error_handlers(app: Flask) -> None:
    """Register global JSON error handlers on the Flask app.

    Args:
        app: Flask application instance.
    """

    @app.errorhandler(AppError)
    def handle_app_error(exc: AppError):
        """Serialize domain errors.

        Args:
            exc: Raised application error.

        Returns:
            tuple: JSON response and status code.
        """
        return jsonify(
            _error_payload(
                status_code=exc.status_code,
                message=exc.message,
                detail=exc.message,
            )
        ), exc.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(exc: ValidationError):
        """Serialize Pydantic validation errors as HTTP 422.

        Args:
            exc: Pydantic validation failure.

        Returns:
            tuple: JSON response and status code.
        """
        return jsonify(
            _error_payload(
                status_code=422,
                message='Validation error',
                detail=exc.errors(),
            )
        ), 422

    @app.errorhandler(404)
    def handle_not_found(_exc):
        """Serialize unknown routes as HTTP 404.

        Returns:
            tuple: JSON response and status code.
        """
        return jsonify(
            _error_payload(
                status_code=404,
                message='Not found',
                detail='Not found',
            )
        ), 404
