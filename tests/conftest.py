import pytest

from api.app_factory import create_app
from core.config import settings
from db.session import configure_engine


@pytest.fixture()
def app(tmp_path, monkeypatch):
    db_path = tmp_path / 'test.db'
    uploads = tmp_path / 'uploads'
    exports = tmp_path / 'exports'
    logs = tmp_path / 'logs'
    uploads.mkdir()
    exports.mkdir()
    logs.mkdir()

    monkeypatch.setattr(settings, 'db_path', db_path)
    monkeypatch.setattr(settings, 'data_dir', tmp_path)
    monkeypatch.setattr(settings, 'uploads_dir', uploads)
    monkeypatch.setattr(settings, 'exports_dir', exports)
    monkeypatch.setattr(settings, 'logs_dir', logs)
    monkeypatch.setattr(settings, 'api_key', 'demo-secret')
    monkeypatch.setattr(
        settings,
        'cors_origins',
        ['http://localhost:3000', 'http://127.0.0.1:5000'],
    )

    configure_engine(f'sqlite:///{db_path.as_posix()}')
    application = create_app(with_db=True)
    application.config['TESTING'] = True
    yield application


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def auth_headers():
    return {'X-API-Key': 'demo-secret'}


@pytest.fixture()
def sample_payload() -> dict[str, object]:
    return {
        'sku': 'SKU-TEST-01',
        'name': 'Cable USB',
        'description': 'USB-C',
        'quantity': 5,
        'unit_price': 9.9,
        'category': 'cables',
        'is_active': True,
    }


@pytest.fixture()
def created_product(client, auth_headers, sample_payload):
    response = client.post(
        '/api/inventory/products',
        json=sample_payload,
        headers=auth_headers,
    )
    assert response.status_code == 201
    return response.get_json()
