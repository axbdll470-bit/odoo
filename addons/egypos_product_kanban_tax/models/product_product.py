# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class ProductProduct(models.Model):
    _inherit = 'product.product'

    price_tax_included = fields.Monetary(
        string='Sales Price (Tax Incl.)',
        related='product_tmpl_id.price_tax_included',
        currency_field='currency_id',
        readonly=True,
    )
