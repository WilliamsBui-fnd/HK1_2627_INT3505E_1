"""Handlers được ánh xạ từ operationId trong products.yaml."""

PRODUCTS = [{"id": 1, "name": "Bút bi", "price_cents": 150}]


def list_products():
    return PRODUCTS, 200


def create_product(body):
    product = {"id": max((item["id"] for item in PRODUCTS), default=0) + 1, **body}
    PRODUCTS.append(product)
    return product, 201
