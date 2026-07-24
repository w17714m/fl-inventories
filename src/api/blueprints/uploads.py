"""Upload endpoints for product images."""

import uuid
from pathlib import Path

from flask import Blueprint, g, jsonify, request, send_from_directory
from werkzeug.utils import secure_filename

from api.errors import BadRequestError, NotFoundError, UnsupportedMediaError
from core.config import settings
from schemas.common import UploadResult
from services.inventory_service import build_inventory_service

bp = Blueprint('uploads', __name__, url_prefix='/api/uploads')


@bp.post('/product-image')
def upload_product_image():
    """Upload an image for an existing product SKU.

    Returns:
        tuple: Upload result JSON and HTTP 201.

    Raises:
        BadRequestError: When SKU/file content is invalid.
        UnsupportedMediaError: When file extension is not allowed.
        NotFoundError: When the SKU does not exist.
    """
    sku = (request.form.get('sku') or '').strip()
    notes = request.form.get('notes')
    image = request.files.get('image')

    if len(sku) < 3 or len(sku) > 64:
        raise BadRequestError('Invalid SKU')
    if image is None or image.filename is None or image.filename == '':
        raise BadRequestError('Filename is required')

    suffix = Path(image.filename).suffix.lower()
    if suffix not in settings.allowed_image_extensions:
        raise UnsupportedMediaError('Unsupported image type')

    content = image.read()
    if len(content) == 0:
        raise BadRequestError('Empty file')
    if len(content) > settings.max_upload_bytes:
        raise BadRequestError('File too large (max 2MB)')

    service = build_inventory_service(g.db)
    product = service.get_by_sku(sku)
    if product is None:
        raise NotFoundError('Product SKU not found')

    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    filename = f'{sku}-{uuid.uuid4().hex}{suffix}'
    safe_name = secure_filename(filename)
    target = settings.uploads_dir / safe_name
    target.write_bytes(content)

    service.set_image_filename(sku, safe_name)
    body = UploadResult(sku=sku, filename=safe_name, notes=notes).model_dump()
    return jsonify(body), 201


@bp.get('/files/<path:filename>')
def get_uploaded_file(filename: str):
    """Serve a previously uploaded file by safe basename.

    Args:
        filename: Requested file name (path traversal stripped).

    Returns:
        Response: File download response.

    Raises:
        NotFoundError: When the file does not exist.
    """
    safe_name = Path(filename).name
    target = settings.uploads_dir / safe_name
    if not target.exists() or not target.is_file():
        raise NotFoundError('File not found')
    return send_from_directory(settings.uploads_dir, safe_name)
