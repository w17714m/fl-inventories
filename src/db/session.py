"""Database engine and session factory helpers."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from core.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={'check_same_thread': False},
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session and always close it.

    Yields:
        Session: Request-scoped database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def configure_engine(database_url: str) -> None:
    """Rebind the global engine/sessionmaker (used by tests).

    Args:
        database_url: SQLAlchemy database URL.
    """
    global engine, SessionLocal
    engine = create_engine(
        database_url,
        connect_args={'check_same_thread': False},
    )
    SessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )
