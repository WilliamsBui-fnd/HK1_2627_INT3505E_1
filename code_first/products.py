from flask.views import MethodView
from flask_smorest import Blueprint

from schemas import ProductInSchema, ProductOutSchema

PRODUCTS = [{"id": 1, "name": "Bút bi", "price_cents": 150}]

blp = Blueprint("products", __name__, url_prefix="/products", description="Product API")


class ProductList(MethodView):

    @blp.response(200, ProductOutSchema(many=True))
    def get(self):
        return PRODUCTS

    @blp.arguments(ProductInSchema)
    @blp.response(201, ProductOutSchema)
    def post(self, data):
        product = {"id": len(PRODUCTS) + 1, **data}

        PRODUCTS.append(product)
        return product


blp.add_url_rule("", view_func=ProductList.as_view("product_list"))
