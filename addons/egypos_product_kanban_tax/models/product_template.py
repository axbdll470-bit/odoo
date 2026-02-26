# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    price_tax_included = fields.Monetary(
        string='Sales Price (Tax Incl.)',
        compute='_compute_price_tax_included',
        currency_field='currency_id',
    )

    @api.depends('list_price', 'taxes_id', 'company_id', 'currency_id')
    def _compute_price_tax_included(self):
        for template in self:
            company = template.company_id or self.env.company
            currency = template.currency_id or company.currency_id
            price = template.list_price or 0.0
            taxes = template.taxes_id.filtered(
                lambda tax: not tax.company_id or tax.company_id == company
            )
            if taxes:
                tax_res = taxes.with_company(company).compute_all(
                    price,
                    currency,
                    quantity=1.0,
                    product=template.product_variant_id,
                    partner=False,
                )
                template.price_tax_included = tax_res['total_included']
            else:
                template.price_tax_included = price
