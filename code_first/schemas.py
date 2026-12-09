from marshmallow import Schema, fields, validate


class ProductInSchema(Schema):
    name = fields.Str(required=True)
    price_cents = fields.Int(required=True, validate=validate.Range(min=0))


class ProductOutSchema(Schema):
    id = fields.Int()
    name = fields.Str()
    price_cents = fields.Int()
