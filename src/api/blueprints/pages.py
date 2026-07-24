"""HTML pages blueprint for the inventory demo UI."""

import uuid

from flask import Blueprint, g, redirect, render_template, request, url_for

from api.validation import parse_form
from schemas.inventory import ProductCreate, ProductListQuery
from services.inventory_service import build_inventory_service

bp = Blueprint('pages', __name__)


@bp.get('/health')
def health():
    """Return a simple health check payload.

    Returns:
        tuple: Status dict and HTTP 200.
    """
    return {'status': 'ok'}, 200


@bp.get('/')
def index():
    """Render the product listing page with optional filters.

    Returns:
        str: Rendered HTML page.
    """
    service = build_inventory_service(g.db)
    query = ProductListQuery.model_validate(request.args.to_dict())
    products = service.list_products(
        q=query.q,
        category=query.category,
        min_qty=query.min_qty,
        max_qty=query.max_qty,
        is_active=query.is_active,
        skip=0,
        limit=200,
    )
    return render_template(
        'index.html',
        products=products,
        filters={
            'q': query.q or '',
            'category': query.category or '',
            'min_qty': '' if query.min_qty is None else str(query.min_qty),
            'max_qty': '' if query.max_qty is None else str(query.max_qty),
            'is_active': (
                ''
                if query.is_active is None
                else ('true' if query.is_active else 'false')
            ),
        },
    )


@bp.get('/ui/products/new')
def product_new_form():
    """Render the create-product form.

    Returns:
        str: Rendered HTML page.
    """
    return render_template('product_form.html')


@bp.post('/ui/products')
@parse_form(ProductCreate)
def product_create_from_form(payload: ProductCreate):
    """Create a product from an HTML form submission.

    Args:
        payload: Validated create payload from form fields.

    Returns:
        Response: Redirect to the listing page.
    """
    service = build_inventory_service(g.db)
    service.create_product(payload)
    return redirect(url_for('pages.index'), code=303)


@bp.get('/ui/products/<uuid:product_id>')
def product_detail(product_id: uuid.UUID):
    """Render product detail page.

    Args:
        product_id: Product identifier.

    Returns:
        str: Rendered HTML page.
    """
    service = build_inventory_service(g.db)
    product = service.get_product(product_id)
    return render_template('product_detail.html', product=product)


@bp.get('/ui/products/<uuid:product_id>/edit')
def product_edit(product_id: uuid.UUID):
    """Render product edit page for PUT/PATCH flows.

    Args:
        product_id: Product identifier.

    Returns:
        str: Rendered HTML page.
    """
    service = build_inventory_service(g.db)
    product = service.get_product(product_id)
    return render_template('product_edit.html', product=product)


@bp.get('/ui/upload')
def upload_page():
    """Render the image upload page.

    Returns:
        str: Rendered HTML page.
    """
    sku = request.args.get('sku') or ''
    return render_template('upload.html', sku=sku)


@bp.get('/ui/ws')
def ws_page():
    """Render the WebSocket demo page.

    Returns:
        str: Rendered HTML page.
    """
    return render_template('ws_demo.html')
