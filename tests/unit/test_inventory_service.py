import uuid

import pytest

from api.errors import BadRequestError, ConflictError, NotFoundError
from db import session as db_session
from repositories.product_repository import SqlAlchemyProductRepository
from schemas.inventory import ProductUpdate, StockAdjust
from services.inventory_service import InventoryService
from tests.factories import make_product_payload


@pytest.mark.unit
def test_create_and_list_products(app):
    with app.app_context():
        db = db_session.SessionLocal()
        try:
            service = InventoryService(SqlAlchemyProductRepository(db))
            created = service.create_product(make_product_payload(sku='SKU-U-01'))
            items = service.list_products(
                q='Factory',
                category=None,
                min_qty=None,
                max_qty=None,
                is_active=True,
                skip=0,
                limit=10,
            )
            assert created.sku == 'SKU-U-01'
            assert any(item.sku == 'SKU-U-01' for item in items)
        finally:
            db.close()


@pytest.mark.unit
def test_duplicate_sku_raises_conflict(app):
    with app.app_context():
        db = db_session.SessionLocal()
        try:
            service = InventoryService(SqlAlchemyProductRepository(db))
            service.create_product(make_product_payload(sku='SKU-DUP'))
            with pytest.raises(ConflictError):
                service.create_product(make_product_payload(sku='SKU-DUP'))
        finally:
            db.close()


@pytest.mark.unit
def test_not_found_and_negative_stock(app):
    with app.app_context():
        db = db_session.SessionLocal()
        try:
            service = InventoryService(SqlAlchemyProductRepository(db))
            product = service.create_product(
                make_product_payload(sku='SKU-NEG', quantity=1)
            )
            missing = uuid.UUID('00000000-0000-0000-0000-000000000099')
            with pytest.raises(NotFoundError):
                service.get_product(missing)
            with pytest.raises(BadRequestError):
                service.adjust_stock(product.id, StockAdjust(delta=-5, reason='sale'))
            updated = service.update_product(
                product.id,
                ProductUpdate(name='Renamed'),
            )
            assert updated.name == 'Renamed'
            service.delete_product(product.id)
            with pytest.raises(NotFoundError):
                service.get_product(product.id)
        finally:
            db.close()
