import time

import pytest


@pytest.mark.integration
def test_full_crud_export_flow(client, auth_headers):
    create = client.post(
        '/api/inventory/products',
        json={
            'sku': 'SKU-INT-01',
            'name': 'Integration Item',
            'description': 'flow',
            'quantity': 4,
            'unit_price': 15.0,
            'category': 'integration',
            'is_active': True,
        },
        headers=auth_headers,
    )
    assert create.status_code == 201
    product_id = create.get_json()['id']

    patch = client.patch(
        f'/api/inventory/products/{product_id}',
        json={'name': 'Integration Updated'},
        headers=auth_headers,
    )
    assert patch.status_code == 200

    adjust = client.post(
        f'/api/inventory/products/{product_id}/adjust-stock',
        json={'delta': 1, 'reason': 'integration'},
        headers=auth_headers,
    )
    assert adjust.status_code == 202
    assert adjust.get_json()['quantity'] == 5

    export = client.get('/api/inventory/export', headers=auth_headers)
    assert export.status_code == 202
    filename = export.get_json()['file']
    time.sleep(0.2)

    listing = client.get('/api/inventory/products?q=Integration')
    assert listing.status_code == 200
    assert any(item['id'] == product_id for item in listing.get_json())

    delete = client.delete(
        f'/api/inventory/products/{product_id}',
        headers=auth_headers,
    )
    assert delete.status_code == 204
    assert filename.endswith('.csv')
