from odoo import models, fields, api

class AlternativeProductWizard(models.TransientModel):
    _name = 'egypos.alternative.product.wizard'
    _description = 'Select Alternative Product'

    line_id = fields.Many2one('sale.order.line', string='Sales Order Line')
    product_id = fields.Many2one('product.product', string='Current Product', readonly=True)
    alternative_ids = fields.Many2many('product.product', string='Alternatives', compute='_compute_alternatives')
    selected_alternative_id = fields.Many2one('product.product', string='Select Alternative', required=True, domain="[('id', 'in', alternative_ids)]")

    @api.depends('product_id')
    def _compute_alternatives(self):
        for wizard in self:
            if wizard.product_id:
                wizard.alternative_ids = wizard.product_id.get_egypos_alternatives()
            else:
                wizard.alternative_ids = False

    def action_replace(self):
        self.ensure_one()
        if self.line_id:
            # Update existing line
            self.line_id.product_id = self.selected_alternative_id
            # Trigger onchange logic if needed (manually or reliance on UI)
            # In Odoo 19, writing to product_id usually triggers recomputes
        else:
            # Handling unsaved line case?
            # If line_id is not set, we might be in a "virtual" context.
            # We logic requires client-side handling to update the view.
            return {'type': 'ir.actions.act_window_close'}
            
        return {'type': 'ir.actions.act_window_close'}
