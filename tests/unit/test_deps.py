import pytest

from api.deps import require_api_key
from api.errors import UnauthorizedError
from core.config import settings


@pytest.mark.unit
def test_require_api_key_decorator(app, monkeypatch):
    monkeypatch.setattr(settings, 'api_key', 'demo-secret')

    @require_api_key
    def protected():
        return 'ok'

    with app.test_request_context(headers={'X-API-Key': 'demo-secret'}):
        assert protected() == 'ok'

    with app.test_request_context(headers={'X-API-Key': 'wrong'}):
        with pytest.raises(UnauthorizedError):
            protected()

    with app.test_request_context():
        with pytest.raises(UnauthorizedError):
            protected()
