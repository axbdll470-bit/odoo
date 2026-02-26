from odoo import models, fields, api


class CarServiceLine(models.Model):
    _inherit = 'car.service.line'

    egypos_has_alternatives = fields.Boolean(
        string='Has Alternatives',
        compute='_compute_egypos_has_alternatives',
        store=False,
    )

    @api.depends('product_id')
    def _compute_egypos_has_alternatives(self):
        for line in self:
            if line.product_id:
                alts = line.product_id.get_egypos_alternatives()
                line.egypos_has_alternatives = bool(alts)
            else:
                line.egypos_has_alternatives = False
