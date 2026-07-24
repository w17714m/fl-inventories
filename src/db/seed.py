"""Seed helpers for demo inventory data."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.product import Product


def seed_if_empty(db: Session) -> None:
    """Insert demo products when the table is empty.

    Args:
        db: Active SQLAlchemy session.
    """
    count = db.scalar(select(func.count()).select_from(Product))
    if count and count > 0:
        return

    products = [
        Product(
            sku='SKU-001',
            name='Teclado mecanico',
            description='Switch blue, RGB',
            quantity=25,
            unit_price=45.5,
            category='peripherals',
            is_active=True,
        ),
        Product(
            sku='SKU-002',
            name='Mouse inalambrico',
            description='Ergonomico 2.4GHz',
            quantity=40,
            unit_price=22.0,
            category='peripherals',
            is_active=True,
        ),
        Product(
            sku='SKU-003',
            name='Monitor 27',
            description='IPS 144Hz',
            quantity=12,
            unit_price=289.99,
            category='displays',
            is_active=True,
        ),
        Product(
            sku='SKU-004',
            name='SSD 1TB',
            description='NVMe Gen4',
            quantity=18,
            unit_price=99.9,
            category='storage',
            is_active=True,
        ),
        Product(
            sku='SKU-005',
            name='Webcam HD',
            description='1080p con microfono',
            quantity=0,
            unit_price=39.5,
            category='peripherals',
            is_active=False,
        ),
    ]
    db.add_all(products)
    db.commit()
