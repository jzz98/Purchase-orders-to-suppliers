from odoo import fields, models

class ProductModel(models.Model):
    _name = "product.product"
    
    userId = fields.Many2one("res.users", string="User id order")
    productName = fields.Char(
        string='Field Name',
    )

    productPrice = fields.Integer(
        string='productPrice',
    )
    
    productStock = fields.Integer(
        string='productStock'
    )