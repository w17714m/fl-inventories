import uuid
from unittest.mock import MagicMock

import pytest
from sqlalchemy.exc import IntegrityError

from api.errors import ConflictError, NotFoundError
from db import session as db_session
from repositories.product_repository import SqlAlchemyProductRepository
from schemas.inventory import ProductReplace
from services.inventory_service import InventoryService, build_inventory_service
from tests.factories import make_product_payload


@pytest.mark.unit
def test_repository_filters_and_rollback(app):
    with app.app_context():
        db = db_session.SessionLocal()
        try:
            repo = SqlAlchemyProductRepository(db)
            service = InventoryService(repo)
            service.create_product(
                make_product_payload(sku='SKU-MAX', quantity=8, category='storage')
            )
            service.create_product(
                make_product_payload(sku='SKU-MIN', quantity=1, category='storage')
            )
            rows = repo.find_many(
                q=None,
                category='storage',
                min_qty=2,
                max_qty=10,
                is_active=True,
                skip=0,
                limit=50,
            )
            assert all(2 <= item.quantity <= 10 for item in rows)
            repo.rollback()
            assert repo.get_by_sku('SKU-MAX') is not None
        finally:
            db.close()


@pytest.mark.unit
def test_replace_conflict_and_set_image_missing(app):
    with app.app_context():
        db = db_session.SessionLocal()
        try:
            service = build_inventory_service(db)
            first = service.create_product(make_product_payload(sku='SKU-R1'))
            service.create_product(make_product_payload(sku='SKU-R2'))
            with pytest.raises(ConflictError):
                service.replace_product(
                    first.id,
                    ProductReplace(
                        sku='SKU-R2',
                        name='X',
                        description=None,
                        quantity=1,
                        unit_price=1.0,
                        category='c',
                        is_active=True,
                    ),
                )
            with pytest.raises(NotFoundError):
                service.set_image_filename('SKU-MISSING', 'x.png')
            assert service.get_by_sku('SKU-R1') is not None
            assert service.all_products_as_dicts()
        finally:
            db.close()


@pytest.mark.unit
def test_create_conflict_from_integrity_error():
    repo = MagicMock()
    product = MagicMock()
    repo.add.return_value = product
    repo.commit.side_effect = IntegrityError('stmt', {}, Exception('dup'))
    service = InventoryService(repo)
    with pytest.raises(ConflictError):
        service.create_product(make_product_payload(sku='SKU-INT'))


@pytest.mark.unit
def test_repository_commit_integrity_reraises(app):
    with app.app_context():
        db = db_session.SessionLocal()
        try:
            repo = SqlAlchemyProductRepository(db)
            service = InventoryService(repo)
            service.create_product(make_product_payload(sku='SKU-C1'))
            from models.product import Product

            duplicate = Product(
                id=uuid.uuid4(),
                sku='SKU-C1',
                name='Dup',
                description=None,
                quantity=1,
                unit_price=1.0,
                category='c',
                is_active=True,
            )
            repo.add(duplicate)
            with pytest.raises(IntegrityError):
                repo.commit()
        finally:
            db.close()
