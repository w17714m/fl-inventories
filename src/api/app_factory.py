"""Application factory for the Flask inventory API."""

from flask import Flask, g
from flask_cors import CORS

from api import register_error_handlers
from api.blueprints import inventory, pages, uploads, ws
from core.config import settings
from db import session as db_session
from db.base import Base
from db.seed import seed_if_empty


def ensure_dirs() -> None:
    """Create runtime directories for data, uploads, exports and logs."""
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    settings.exports_dir.mkdir(parents=True, exist_ok=True)
    settings.logs_dir.mkdir(parents=True, exist_ok=True)


def init_db() -> None:
    """Create database tables and seed demo products when empty."""
    Base.metadata.create_all(bind=db_session.engine)
    db = db_session.SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()


def create_app(*, with_db: bool = True) -> Flask:
    """Build and configure the Flask application.

    Args:
        with_db: Whether to initialize schema and seed data.

    Returns:
        Flask: Configured application instance.
    """
    ensure_dirs()
    app = Flask(
        __name__,
        template_folder=str(settings.templates_dir),
        static_folder=str(settings.static_dir),
        static_url_path='/static',
    )
    app.config['SECRET_KEY'] = settings.api_key
    app.config['APP_TITLE'] = settings.app_title
    app.config['APP_VERSION'] = settings.app_version

    CORS(
        app,
        origins=settings.cors_origins,
        methods=settings.cors_methods,
        allow_headers=settings.cors_allow_headers,
        expose_headers=settings.cors_expose_headers,
        supports_credentials=settings.cors_supports_credentials,
    )

    register_error_handlers(app)

    @app.before_request
    def open_db():
        """Open a SQLAlchemy session for the current request."""
        g.db = db_session.SessionLocal()

    @app.teardown_appcontext
    def close_db(_exc=None):
        """Close the request-scoped SQLAlchemy session."""
        db = g.pop('db', None)
        if db is not None:
            db.close()

    @app.context_processor
    def inject_globals():
        """Inject shared template variables.

        Returns:
            dict[str, str]: Values available in all templates.
        """
        return {
            'api_key': settings.api_key,
            'app_title': settings.app_title,
        }

    app.register_blueprint(inventory.bp)
    app.register_blueprint(uploads.bp)
    app.register_blueprint(pages.bp)
    app.register_blueprint(ws.bp)
    ws.init_sock(app)

    if with_db:
        with app.app_context():
            init_db()

    return app
