import pytest


@pytest.mark.api
def test_list_seed_products(client):
    response = client.get('/api/inventory/products')
    assert response.status_code == 200
    assert len(response.get_json()) >= 5


@pytest.mark.api
def test_crud_flow(client, auth_headers, sample_payload):
    created = client.post(
        '/api/inventory/products',
        json=sample_payload,
        headers=auth_headers,
    )
    assert created.status_code == 201
    body = created.get_json()
    product_id = body['id']
    assert created.headers.get('X-Session-Seen') == 'missing'

    client.set_cookie('session_id', 'sess-1')
    created2 = client.post(
        '/api/inventory/products',
        json={**sample_payload, 'sku': 'SKU-TEST-02'},
        headers=auth_headers,
    )
    assert created2.status_code == 201
    assert created2.headers.get('X-Session-Seen') == 'sess-1'

    got = client.get(f'/api/inventory/products/{product_id}')
    assert got.status_code == 200
    assert got.get_json()['sku'] == 'SKU-TEST-01'

    replaced = client.put(
        f'/api/inventory/products/{product_id}',
        json={**sample_payload, 'name': 'Cable USB Pro'},
        headers=auth_headers,
    )
    assert replaced.status_code == 200
    assert replaced.get_json()['name'] == 'Cable USB Pro'

    patched = client.patch(
        f'/api/inventory/products/{product_id}',
        json={'is_active': False},
        headers=auth_headers,
    )
    assert patched.status_code == 200
    assert patched.get_json()['is_active'] is False

    adjusted = client.post(
        f'/api/inventory/products/{product_id}/adjust-stock',
        json={'delta': 2, 'reason': 'restock'},
        headers=auth_headers,
    )
    assert adjusted.status_code == 202
    assert adjusted.get_json()['quantity'] == 7

    deleted = client.delete(
        f'/api/inventory/products/{product_id}',
        headers=auth_headers,
    )
    assert deleted.status_code == 204


@pytest.mark.api
def test_auth_and_validation_errors(client, sample_payload):
    unauthorized = client.post('/api/inventory/products', json=sample_payload)
    assert unauthorized.status_code == 401

    invalid = client.post(
        '/api/inventory/products',
        json={**sample_payload, 'sku': 'AB', 'unit_price': -1},
        headers={'X-API-Key': 'demo-secret'},
    )
    assert invalid.status_code == 422


@pytest.mark.api
def test_health_and_export(client, auth_headers):
    health = client.get('/api/inventory/health-message')
    assert health.status_code == 200
    assert health.get_json()['message'] == 'inventory-ok'
    assert health.headers.get('X-Inventory-Health') == 'ok'

    export = client.get('/api/inventory/export', headers=auth_headers)
    assert export.status_code == 202
    assert export.get_json()['job'] == 'export'


@pytest.mark.api
def test_filters(client):
    response = client.get(
        '/api/inventory/products',
        query_string={
            'category': 'peripherals',
            'is_active': 'true',
            'min_qty': 1,
        },
    )
    assert response.status_code == 200
    data = response.get_json()
    assert all(item['category'] == 'peripherals' for item in data)
    assert all(item['is_active'] is True for item in data)
