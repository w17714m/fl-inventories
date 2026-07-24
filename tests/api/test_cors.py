import pytest


@pytest.mark.api
def test_cors_preflight_and_headers(client):
    preflight = client.options(
        '/api/inventory/products',
        headers={
            'Origin': 'http://localhost:3000',
            'Access-Control-Request-Method': 'POST',
            'Access-Control-Request-Headers': 'Content-Type,X-API-Key',
        },
    )
    assert preflight.status_code in {200, 204}
    assert preflight.headers.get('Access-Control-Allow-Origin') == 'http://localhost:3000'
    allow_headers = preflight.headers.get('Access-Control-Allow-Headers', '')
    assert 'X-API-Key' in allow_headers or 'x-api-key' in allow_headers.lower()

    response = client.get(
        '/api/inventory/health-message',
        headers={'Origin': 'http://localhost:3000'},
    )
    assert response.status_code == 200
    assert response.headers.get('Access-Control-Allow-Origin') == 'http://localhost:3000'
    expose = response.headers.get('Access-Control-Expose-Headers', '')
    assert 'X-Inventory-Health' in expose or 'x-inventory-health' in expose.lower()

    denied = client.get(
        '/api/inventory/products',
        headers={'Origin': 'http://evil.example'},
    )
    assert denied.headers.get('Access-Control-Allow-Origin') != 'http://evil.example'
