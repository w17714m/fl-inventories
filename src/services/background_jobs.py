"""Background jobs for logging, notifications and exports."""

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

from core.config import settings
from services.ws_hub import hub


def append_inventory_log(line: str) -> None:
    """Append one inventory log line with UTC timestamp.

    Args:
        line: Message body without timestamp.
    """
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = settings.logs_dir / 'inventory.log'
    stamp = datetime.now(timezone.utc).isoformat()
    with log_path.open('a', encoding='utf-8') as handle:
        handle.write(f'{stamp} {line}\n')


def notify_stock_changed(
    product_id: UUID,
    sku: str,
    quantity: int,
    reason: str,
) -> None:
    """Log and broadcast a stock change event.

    Args:
        product_id: Product identifier.
        sku: Product SKU.
        quantity: New quantity.
        reason: Adjustment reason.
    """
    append_inventory_log(
        'stock_changed '
        f'product_id={product_id} sku={sku} quantity={quantity} reason={reason}'
    )
    hub.broadcast(
        {
            'type': 'stock_changed',
            'product_id': str(product_id),
            'sku': sku,
            'quantity': quantity,
            'reason': reason,
        }
    )


def export_products_csv(rows: list[dict[str, object]], filename: str) -> Path:
    """Export product rows to a CSV file.

    Args:
        rows: Serialized product dictionaries.
        filename: Target file name under exports_dir.

    Returns:
        Path: Written CSV path.
    """
    settings.exports_dir.mkdir(parents=True, exist_ok=True)
    target = settings.exports_dir / filename
    fieldnames = [
        'id',
        'sku',
        'name',
        'description',
        'quantity',
        'unit_price',
        'category',
        'is_active',
        'image_filename',
        'created_at',
        'updated_at',
    ]
    with target.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    append_inventory_log(f'export_created file={filename} rows={len(rows)}')
    return target


def export_products_json(rows: list[dict[str, object]], filename: str) -> Path:
    """Export product rows to a JSON file.

    Args:
        rows: Serialized product dictionaries.
        filename: Target file name under exports_dir.

    Returns:
        Path: Written JSON path.
    """
    settings.exports_dir.mkdir(parents=True, exist_ok=True)
    target = settings.exports_dir / filename
    with target.open('w', encoding='utf-8') as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=2, default=str)
    append_inventory_log(f'export_created file={filename} rows={len(rows)}')
    return target
