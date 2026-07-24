"""Inventory service encapsulating product business rules."""

import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.errors import BadRequestError, ConflictError, NotFoundError
from models.product import Product, utc_now
from repositories.product_repository import (
    ProductRepository,
    SqlAlchemyProductRepository,
)
from schemas.inventory import ProductCreate, ProductReplace, ProductUpdate, StockAdjust


class InventoryService:
    """Application service for inventory product operations."""

    def __init__(self, repo: ProductRepository) -> None:
        """Create the service with a product repository.

        Args:
            repo: Persistence port implementing ProductRepository.
        """
        self._repo = repo

    def _get_or_404(self, product_id: uuid.UUID) -> Product:
        """Load a product or raise NotFoundError.

        Args:
            product_id: Product identifier.

        Returns:
            Product: Matching ORM entity.

        Raises:
            NotFoundError: When the product does not exist.
        """
        product = self._repo.get(product_id)
        if product is None:
            raise NotFoundError('Product not found')
        return product

    def get_by_sku(self, sku: str) -> Product | None:
        """Return a product by SKU when present.

        Args:
            sku: Stock keeping unit.

        Returns:
            Product | None: Matching product or None.
        """
        return self._repo.get_by_sku(sku)

    def list_products(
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
        """List products with optional filters and pagination.

        Args:
            q: Free-text filter over name and SKU.
            category: Exact category filter.
            min_qty: Minimum quantity inclusive.
            max_qty: Maximum quantity inclusive.
            is_active: Active flag filter.
            skip: Rows to skip.
            limit: Max rows to return.

        Returns:
            list[Product]: Matching products.
        """
        return self._repo.find_many(
            q=q,
            category=category,
            min_qty=min_qty,
            max_qty=max_qty,
            is_active=is_active,
            skip=skip,
            limit=limit,
        )

    def create_product(self, payload: ProductCreate) -> Product:
        """Persist a new product.

        Args:
            payload: Validated create schema.

        Returns:
            Product: Created entity.

        Raises:
            ConflictError: When SKU already exists.
        """
        product = Product(**payload.model_dump())
        self._repo.add(product)
        try:
            self._repo.commit()
        except IntegrityError as exc:
            raise ConflictError('SKU already exists') from exc
        self._repo.refresh(product)
        return product

    def get_product(self, product_id: uuid.UUID) -> Product:
        """Return one product by id.

        Args:
            product_id: Product identifier.

        Returns:
            Product: Matching entity.
        """
        return self._get_or_404(product_id)

    def replace_product(
        self,
        product_id: uuid.UUID,
        payload: ProductReplace,
    ) -> Product:
        """Replace all mutable product fields.

        Args:
            product_id: Product identifier.
            payload: Full replace schema.

        Returns:
            Product: Updated entity.

        Raises:
            ConflictError: When the new SKU collides.
        """
        product = self._get_or_404(product_id)
        for key, value in payload.model_dump().items():
            setattr(product, key, value)
        product.updated_at = utc_now()
        try:
            self._repo.commit()
        except IntegrityError as exc:
            raise ConflictError('SKU already exists') from exc
        self._repo.refresh(product)
        return product

    def update_product(
        self,
        product_id: uuid.UUID,
        payload: ProductUpdate,
    ) -> Product:
        """Apply a partial update to a product.

        Args:
            product_id: Product identifier.
            payload: Patch schema with optional fields.

        Returns:
            Product: Updated entity.
        """
        product = self._get_or_404(product_id)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(product, key, value)
        product.updated_at = utc_now()
        self._repo.commit()
        self._repo.refresh(product)
        return product

    def delete_product(self, product_id: uuid.UUID) -> None:
        """Delete a product by id.

        Args:
            product_id: Product identifier.
        """
        product = self._get_or_404(product_id)
        self._repo.delete(product)
        self._repo.commit()

    def adjust_stock(
        self,
        product_id: uuid.UUID,
        payload: StockAdjust,
    ) -> Product:
        """Adjust stock by a signed delta.

        Args:
            product_id: Product identifier.
            payload: Delta and reason.

        Returns:
            Product: Updated entity.

        Raises:
            BadRequestError: When resulting stock would be negative.
        """
        product = self._get_or_404(product_id)
        new_qty = product.quantity + payload.delta
        if new_qty < 0:
            raise BadRequestError('Stock cannot be negative')
        product.quantity = new_qty
        product.updated_at = utc_now()
        self._repo.commit()
        self._repo.refresh(product)
        return product

    def set_image_filename(self, sku: str, filename: str) -> Product:
        """Attach an image filename to a product SKU.

        Args:
            sku: Product SKU.
            filename: Stored image file name.

        Returns:
            Product: Updated entity.

        Raises:
            NotFoundError: When SKU does not exist.
        """
        product = self._repo.get_by_sku(sku)
        if product is None:
            raise NotFoundError('Product SKU not found')
        product.image_filename = filename
        product.updated_at = utc_now()
        self._repo.commit()
        self._repo.refresh(product)
        return product

    def all_products_as_dicts(self) -> list[dict[str, object]]:
        """Serialize all products for export jobs.

        Returns:
            list[dict[str, object]]: Product rows as dictionaries.
        """
        products = self._repo.all_ordered()
        rows: list[dict[str, object]] = []
        for product in products:
            rows.append(
                {
                    'id': str(product.id),
                    'sku': product.sku,
                    'name': product.name,
                    'description': product.description,
                    'quantity': product.quantity,
                    'unit_price': product.unit_price,
                    'category': product.category,
                    'is_active': product.is_active,
                    'image_filename': product.image_filename,
                    'created_at': product.created_at.isoformat(),
                    'updated_at': product.updated_at.isoformat(),
                }
            )
        return rows


def build_inventory_service(db: Session) -> InventoryService:
    """Compose InventoryService with the SQLAlchemy repository.

    Args:
        db: Active SQLAlchemy session.

    Returns:
        InventoryService: Ready-to-use service instance.
    """
    return InventoryService(SqlAlchemyProductRepository(db))
