from odoo import models, fields, api

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    egypos_has_alternatives = fields.Boolean(
        string='Has Alternatives',
        compute='_compute_egypos_has_alternatives',
        store=False 
    )

    @api.depends('product_id')
    def _compute_egypos_has_alternatives(self):
        for line in self:
            if line.product_id:
                alts = line.product_id.get_egypos_alternatives()
                line.egypos_has_alternatives = bool(alts)
            else:
                line.egypos_has_alternatives = False

    def action_open_alternative_wizard(self):
        """Opens the alternative product selection wizard."""
        self.ensure_one()
        return {
            'name': 'Select Alternative Product',
            'type': 'ir.actions.act_window',
            'res_model': 'egypos.alternative.product.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_line_id': self.id,
                'default_product_id': self.product_id.id,
                'default_order_id': self.order_id.id,
            }
        }
