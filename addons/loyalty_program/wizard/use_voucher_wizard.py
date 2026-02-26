# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class UseVoucherWizard(models.TransientModel):
    _name = 'loyalty.use.voucher.wizard'
    _description = 'استخدام كوبون ولاء لعميل'

    voucher_id = fields.Many2one(
        'loyalty.voucher',
        string='الكوبون',
        required=True,
        readonly=True,
        ondelete='cascade',
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='العميل',
        required=True,
        help='العميل الذي سيُمنح له النقاط أو المكافأة من الكوبون.',
    )

    def action_use(self):
        self.ensure_one()
        if not self.voucher_id or not self.partner_id:
            raise ValidationError(_('يجب تحديد الكوبون والعميل.'))
        self.voucher_id.action_use(self.partner_id.id)
        return {'type': 'ir.actions.act_window_close'}
