import pytest


@pytest.mark.api
def test_pages_index_and_forms(client, created_product):
    index = client.get('/')
    assert index.status_code == 200
    assert b'Productos' in index.data

    form_page = client.get('/ui/products/new')
    assert form_page.status_code == 200

    create = client.post(
        '/ui/products',
        data={
            'sku': 'SKU-HTML-01',
            'name': 'From Form',
            'description': 'desc',
            'quantity': '2',
            'unit_price': '11.5',
            'category': 'forms',
            'is_active': 'true',
        },
        follow_redirects=False,
    )
    assert create.status_code == 303

    detail = client.get(f"/ui/products/{created_product['id']}")
    assert detail.status_code == 200

    edit = client.get(f"/ui/products/{created_product['id']}/edit")
    assert edit.status_code == 200

    upload = client.get('/ui/upload?sku=SKU-001')
    assert upload.status_code == 200

    ws_page = client.get('/ui/ws')
    assert ws_page.status_code == 200

    health = client.get('/health')
    assert health.status_code == 200
    assert health.get_json()['status'] == 'ok'
