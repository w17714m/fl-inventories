import pytest

from db import session as db_session
from db.seed import seed_if_empty


@pytest.mark.unit
def test_get_db_yields_and_closes():
    gen = db_session.get_db()
    db = next(gen)
    assert db is not None
    gen.close()


@pytest.mark.unit
def test_seed_skips_when_not_empty(app):
    with app.app_context():
        db = db_session.SessionLocal()
        try:
            seed_if_empty(db)
            seed_if_empty(db)
        finally:
            db.close()
