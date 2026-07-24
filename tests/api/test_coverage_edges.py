import io

import pytest

from api.app_factory import create_app


@pytest.mark.api
def test_not_found_handler(client):
    response = client.get('/ruta-que-no-existe')
    assert response.status_code == 404
    body = response.get_json()
    assert body['detail'] == 'Not found'
    assert body['error'] is True
    assert body['path'] == '/ruta-que-no-existe'


@pytest.mark.api
def test_create_app_without_db(tmp_path, monkeypatch):
    from core.config import settings
    from db.session import configure_engine

    monkeypatch.setattr(settings, 'data_dir', tmp_path)
    monkeypatch.setattr(settings, 'uploads_dir', tmp_path / 'uploads')
    monkeypatch.setattr(settings, 'exports_dir', tmp_path / 'exports')
    monkeypatch.setattr(settings, 'logs_dir', tmp_path / 'logs')
    monkeypatch.setattr(settings, 'db_path', tmp_path / 'nodb.db')
    (tmp_path / 'uploads').mkdir()
    (tmp_path / 'exports').mkdir()
    (tmp_path / 'logs').mkdir()
    configure_engine(f'sqlite:///{(tmp_path / "nodb.db").as_posix()}')
    app = create_app(with_db=False)
    assert app is not None
    assert app.config['APP_TITLE']


@pytest.mark.api
def test_inventory_query_edges(client):
    bad_bool = client.get('/api/inventory/products?is_active=maybe')
    assert bad_bool.status_code == 422
    assert bad_bool.get_json()['error'] is True

    false_active = client.get('/api/inventory/products?is_active=false')
    assert false_active.status_code == 200
    assert all(item['is_active'] is False for item in false_active.get_json())

    invalid_skip = client.get('/api/inventory/products?skip=-5')
    assert invalid_skip.status_code == 422

    invalid_limit = client.get('/api/inventory/products?limit=0')
    assert invalid_limit.status_code == 422

    capped = client.get('/api/inventory/products?limit=200&max_qty=100')
    assert capped.status_code == 200

    blanks = client.get(
        '/api/inventory/products',
        query_string={
            'q': '',
            'category': '',
            'min_qty': '',
            'max_qty': '',
            'is_active': '',
        },
    )
    assert blanks.status_code == 200


@pytest.mark.api
def test_pages_active_filters(client):
    active = client.get('/?is_active=true')
    assert active.status_code == 200
    inactive = client.get('/?is_active=false')
    assert inactive.status_code == 200


@pytest.mark.api
def test_upload_edge_cases(client, created_product, monkeypatch):
    from core.config import settings

    short_sku = client.post(
        '/api/uploads/product-image',
        data={'sku': 'AB', 'image': (io.BytesIO(b'x'), 'a.png')},
        content_type='multipart/form-data',
    )
    assert short_sku.status_code == 400

    no_file = client.post(
        '/api/uploads/product-image',
        data={'sku': created_product['sku']},
        content_type='multipart/form-data',
    )
    assert no_file.status_code == 400

    monkeypatch.setattr(settings, 'max_upload_bytes', 3)
    too_big = client.post(
        '/api/uploads/product-image',
        data={
            'sku': created_product['sku'],
            'image': (io.BytesIO(b'12345'), 'big.png'),
        },
        content_type='multipart/form-data',
    )
    assert too_big.status_code == 400

    missing_file = client.get('/api/uploads/files/no-such-file.png')
    assert missing_file.status_code == 404
