from odoo import _, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def action_print_custom_labels(self):
        return {
            'name': _('Custom Address Labels'),
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'print.product.label',
            'context': {
                'default_partner_ids': self.env.context.get('active_ids', []),
                'default_label_type_id': self.env.ref('garazd_label_builder.type_res_partner').id,
            },
            'target': 'current',
        }
