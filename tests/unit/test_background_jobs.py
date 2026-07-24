import pytest

from services import background_jobs


@pytest.mark.unit
def test_export_and_log(tmp_path, monkeypatch):
    monkeypatch.setattr(background_jobs.settings, 'logs_dir', tmp_path / 'logs')
    monkeypatch.setattr(background_jobs.settings, 'exports_dir', tmp_path / 'exports')
    rows = [
        {
            'id': '1',
            'sku': 'A',
            'name': 'n',
            'description': None,
            'quantity': 1,
            'unit_price': 1.0,
            'category': 'c',
            'is_active': True,
            'image_filename': None,
            'created_at': 't',
            'updated_at': 't',
        }
    ]
    csv_path = background_jobs.export_products_csv(rows, 'out.csv')
    json_path = background_jobs.export_products_json(rows, 'out.json')
    assert csv_path.exists()
    assert json_path.exists()
    background_jobs.append_inventory_log('hello')
    assert (tmp_path / 'logs' / 'inventory.log').exists()
    background_jobs.notify_stock_changed(
        product_id=__import__('uuid').uuid4(),
        sku='A',
        quantity=2,
        reason='test',
    )
