import io

import pytest


@pytest.mark.api
def test_upload_ok_and_errors(client, created_product):
    sku = created_product['sku']
    ok = client.post(
        '/api/uploads/product-image',
        data={
            'sku': sku,
            'notes': 'front',
            'image': (io.BytesIO(b'fake-image-bytes'), 'photo.png'),
        },
        content_type='multipart/form-data',
    )
    assert ok.status_code == 201
    filename = ok.get_json()['filename']

    file_resp = client.get(f'/api/uploads/files/{filename}')
    assert file_resp.status_code == 200

    bad_ext = client.post(
        '/api/uploads/product-image',
        data={
            'sku': sku,
            'image': (io.BytesIO(b'x'), 'photo.gif'),
        },
        content_type='multipart/form-data',
    )
    assert bad_ext.status_code == 415

    missing = client.post(
        '/api/uploads/product-image',
        data={
            'sku': 'SKU-NOPE',
            'image': (io.BytesIO(b'x'), 'photo.png'),
        },
        content_type='multipart/form-data',
    )
    assert missing.status_code == 404

    empty = client.post(
        '/api/uploads/product-image',
        data={
            'sku': sku,
            'image': (io.BytesIO(b''), 'photo.png'),
        },
        content_type='multipart/form-data',
    )
    assert empty.status_code == 400
