from odoo import fields, models


class StockPickingType(models.Model):
    _inherit = 'stock.picking.type'

    product_label_format = fields.Selection(selection_add=[
        ('zplxprice_taxinc', 'ZPL Labels (Tax Included Price)'),
    ], ondelete={'zplxprice_taxinc': 'set default'})
