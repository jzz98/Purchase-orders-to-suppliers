from odoo import fields, models

class ProviderModel(models.Model):
    _name = "provider.provider"
    userId = fields.Many2one("res.users", string="User id order")
    
    providerName = fields.Char(
        string='Field Name',
    )

    contact = fields.Char(
        string='contact',
    )
