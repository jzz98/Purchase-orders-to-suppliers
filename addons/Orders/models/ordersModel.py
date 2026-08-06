from odoo import fields, models

class OrdersModel(models.Model):
    _name = "orders.orders"
    userId = fields.Many2one("res.users", string="User id order")

    providerId = fields.Many2one(
        string='field_name',
        comodel_name='provider.provider',
        ondelete='restrict',
    )

    productToOrder = fields.Many2many(
        comodel_name='product.product',
        string='productToOrder',
    )
    
    quantity = fields.Integer(
        string='quantity',
    )
    
    date = fields.Date(
        string='date',
        default=fields.Date.context_today,
    )
    
    price = fields.Integer(
        string='cost',
    )
    