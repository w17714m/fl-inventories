from schemas.inventory import ProductCreate


def make_product_payload(**overrides: object) -> ProductCreate:
    data: dict[str, object] = {
        'sku': 'SKU-FAC-01',
        'name': 'Factory Product',
        'description': 'from factory',
        'quantity': 3,
        'unit_price': 12.5,
        'category': 'misc',
        'is_active': True,
    }
    data.update(overrides)
    return ProductCreate.model_validate(data)
