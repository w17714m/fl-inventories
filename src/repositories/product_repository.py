"""Product persistence port and SQLAlchemy adapter."""

from __future__ import annotations

import uuid
from typing import Protocol

from sqlalchemy import Select, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.product import Product


class ProductRepository(Protocol):
    """Persistence contract used by InventoryService."""

    def get(self, product_id: uuid.UUID) -> Product | None:
        """Load a product by id."""
        ...

    def get_by_sku(self, sku: str) -> Product | None:
        """Load a product by SKU."""
        ...

    def find_many(
        self,
        *,
        q: str | None,
        category: str | None,
        min_qty: int | None,
        max_qty: int | None,
        is_active: bool | None,
        skip: int,
        limit: int,
    ) -> list[Product]:
        """List products with filters and pagination."""
        ...

    def add(self, product: Product) -> Product:
        """Stage a product for insert."""
        ...

    def delete(self, product: Product) -> None:
        """Stage a product for delete."""
        ...

    def commit(self) -> None:
        """Commit the current unit of work."""
        ...

    def rollback(self) -> None:
        """Rollback the current unit of work."""
        ...

    def refresh(self, product: Product) -> None:
        """Refresh an entity from the database."""
        ...

    def all_ordered(self) -> list[Product]:
        """Return all products ordered by SKU."""
        ...


class SqlAlchemyProductRepository:
    """SQLAlchemy implementation of ProductRepository."""

    def __init__(self, db: Session) -> None:
        """Bind the repository to a session.

        Args:
            db: Active SQLAlchemy session.
        """
        self._db = db

    def get(self, product_id: uuid.UUID) -> Product | None:
        """Load a product by id.

        Args:
            product_id: Product identifier.

        Returns:
            Product | None: Entity or None.
        """
        return self._db.get(Product, product_id)

    def get_by_sku(self, sku: str) -> Product | None:
        """Load a product by SKU.

        Args:
            sku: Stock keeping unit.

        Returns:
            Product | None: Entity or None.
        """
        return self._db.scalar(select(Product).where(Product.sku == sku))

    def find_many(
        self,
        *,
        q: str | None,
        category: str | None,
        min_qty: int | None,
        max_qty: int | None,
        is_active: bool | None,
        skip: int,
        limit: int,
    ) -> list[Product]:
        """List products with optional filters.

        Args:
            q: Free-text filter.
            category: Category filter.
            min_qty: Minimum quantity.
            max_qty: Maximum quantity.
            is_active: Active flag filter.
            skip: Offset.
            limit: Limit.

        Returns:
            list[Product]: Matching rows.
        """
        stmt: Select[tuple[Product]] = select(Product)
        if q:
            like = f'%{q}%'
            stmt = stmt.where(
                (Product.name.ilike(like)) | (Product.sku.ilike(like))
            )
        if category:
            stmt = stmt.where(Product.category == category)
        if min_qty is not None:
            stmt = stmt.where(Product.quantity >= min_qty)
        if max_qty is not None:
            stmt = stmt.where(Product.quantity <= max_qty)
        if is_active is not None:
            stmt = stmt.where(Product.is_active.is_(is_active))
        stmt = stmt.offset(skip).limit(limit).order_by(Product.sku)
        return list(self._db.scalars(stmt).all())

    def add(self, product: Product) -> Product:
        """Stage a product insert.

        Args:
            product: Entity to insert.

        Returns:
            Product: Same entity instance.
        """
        self._db.add(product)
        return product

    def delete(self, product: Product) -> None:
        """Stage a product delete.

        Args:
            product: Entity to delete.
        """
        self._db.delete(product)

    def commit(self) -> None:
        """Commit or rollback on integrity errors.

        Raises:
            IntegrityError: When a constraint fails.
        """
        try:
            self._db.commit()
        except IntegrityError:
            self._db.rollback()
            raise

    def rollback(self) -> None:
        """Rollback the current transaction."""
        self._db.rollback()

    def refresh(self, product: Product) -> None:
        """Refresh entity state from the database.

        Args:
            product: Entity to refresh.
        """
        self._db.refresh(product)

    def all_ordered(self) -> list[Product]:
        """Return every product ordered by SKU.

        Returns:
            list[Product]: All products.
        """
        return list(self._db.scalars(select(Product).order_by(Product.sku)).all())
