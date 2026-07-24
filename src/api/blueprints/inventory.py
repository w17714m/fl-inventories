"""Inventory REST blueprint with Pydantic-validated inputs."""

import threading
import uuid
from datetime import datetime, timezone

from flask import Blueprint, g, jsonify

from api.deps import read_session_id, require_api_key
from api.validation import parse_args, parse_body
from schemas.common import MessageOut
from schemas.inventory import (
    ExportAccepted,
    ProductCreate,
    ProductListQuery,
    ProductOut,
    ProductReplace,
    ProductUpdate,
    StockAdjust,
)
from services import background_jobs
from services.inventory_service import build_inventory_service

bp = Blueprint('inventory', __name__, url_prefix='/api/inventory')


def _run_background(target, *args) -> None:
    """Run a callable in a daemon thread after the response path.

    Args:
        target: Callable to execute.
        *args: Positional arguments for the callable.
    """
    thread = threading.Thread(target=target, args=args, daemon=True)
    thread.start()


@bp.get('/products')
@parse_args(ProductListQuery)
def list_products(query: ProductListQuery):
    """List products using validated query filters.

    Args:
        query: Validated list filters and pagination.

    Returns:
        tuple: JSON list of products and HTTP 200.
    """
    service = build_inventory_service(g.db)
    products = service.list_products(
        q=query.q,
        category=query.category,
        min_qty=query.min_qty,
        max_qty=query.max_qty,
        is_active=query.is_active,
        skip=query.skip,
        limit=query.limit,
    )
    payload = [
        ProductOut.model_validate(item).model_dump(mode='json') for item in products
    ]
    return jsonify(payload), 200


@bp.get('/products/<uuid:product_id>')
def get_product(product_id: uuid.UUID):
    """Return one product by id.

    Args:
        product_id: Product identifier.

    Returns:
        tuple: JSON product and HTTP 200.
    """
    service = build_inventory_service(g.db)
    product = service.get_product(product_id)
    return jsonify(ProductOut.model_validate(product).model_dump(mode='json')), 200


@bp.post('/products')
@require_api_key
@parse_body(ProductCreate)
def create_product(payload: ProductCreate):
    """Create a product from a validated JSON body.

    Args:
        payload: Validated create payload.

    Returns:
        Response: JSON product with HTTP 201 and session header.
    """
    service = build_inventory_service(g.db)
    product = service.create_product(payload)
    body = ProductOut.model_validate(product).model_dump(mode='json')
    session_id = read_session_id()
    response = jsonify(body)
    response.status_code = 201
    response.headers['X-Session-Seen'] = session_id if session_id else 'missing'
    return response


@bp.put('/products/<uuid:product_id>')
@require_api_key
@parse_body(ProductReplace)
def replace_product(product_id: uuid.UUID, payload: ProductReplace):
    """Replace a product completely.

    Args:
        product_id: Product identifier.
        payload: Validated replace payload.

    Returns:
        tuple: JSON product and HTTP 200.
    """
    service = build_inventory_service(g.db)
    product = service.replace_product(product_id, payload)
    return jsonify(ProductOut.model_validate(product).model_dump(mode='json')), 200


@bp.patch('/products/<uuid:product_id>')
@require_api_key
@parse_body(ProductUpdate)
def update_product(product_id: uuid.UUID, payload: ProductUpdate):
    """Apply a partial product update.

    Args:
        product_id: Product identifier.
        payload: Validated patch payload.

    Returns:
        tuple: JSON product and HTTP 200.
    """
    service = build_inventory_service(g.db)
    product = service.update_product(product_id, payload)
    return jsonify(ProductOut.model_validate(product).model_dump(mode='json')), 200


@bp.delete('/products/<uuid:product_id>')
@require_api_key
def delete_product(product_id: uuid.UUID):
    """Delete a product by id.

    Args:
        product_id: Product identifier.

    Returns:
        tuple: Empty body and HTTP 204.
    """
    service = build_inventory_service(g.db)
    service.delete_product(product_id)
    return '', 204


@bp.post('/products/<uuid:product_id>/adjust-stock')
@require_api_key
@parse_body(StockAdjust)
def adjust_stock(product_id: uuid.UUID, payload: StockAdjust):
    """Adjust stock and schedule a background notification.

    Args:
        product_id: Product identifier.
        payload: Validated stock adjustment.

    Returns:
        tuple: JSON product and HTTP 202.
    """
    service = build_inventory_service(g.db)
    product = service.adjust_stock(product_id, payload)
    _run_background(
        background_jobs.notify_stock_changed,
        product.id,
        product.sku,
        product.quantity,
        payload.reason,
    )
    return jsonify(ProductOut.model_validate(product).model_dump(mode='json')), 202


@bp.get('/export')
@require_api_key
def export_products():
    """Schedule a CSV export of all products.

    Returns:
        tuple: Accepted job payload and HTTP 202.
    """
    service = build_inventory_service(g.db)
    rows = service.all_products_as_dicts()
    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
    filename = f'products-{stamp}.csv'
    _run_background(background_jobs.export_products_csv, rows, filename)
    body = ExportAccepted(
        job='export',
        file=filename,
        message='Export scheduled',
    ).model_dump()
    return jsonify(body), 202


@bp.get('/health-message')
def health_message():
    """Return inventory health payload with custom header.

    Returns:
        tuple: JSON message and HTTP 200.
    """
    payload = MessageOut(message='inventory-ok').model_dump()
    response = jsonify(payload)
    response.headers['X-Inventory-Health'] = 'ok'
    return response, 200
