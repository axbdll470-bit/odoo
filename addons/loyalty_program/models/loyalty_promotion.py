# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import date


class LoyaltyPromotion(models.Model):
    _name = 'loyalty.promotion'
    _description = 'حملة ترويجية ولاء (نقاط مضاعفة / عروض)'

    name = fields.Char(string='اسم الحملة', required=True, translate=True)
    program_id = fields.Many2one('loyalty.program', string='برنامج الولاء', required=True, ondelete='cascade')
    date_from = fields.Date(string='من تاريخ', required=True)
    date_to = fields.Date(string='إلى تاريخ', required=True)
    points_multiplier = fields.Float(string='مضاعف النقاط', default=2.0, help='مثال: 2 = نقاط مضاعفة خلال فترة الحملة')
    active = fields.Boolean(default=True)
    note = fields.Text(string='ملاحظات')

    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for p in self:
            if p.date_to < p.date_from:
                raise ValidationError(_('تاريخ النهاية يجب أن يكون بعد تاريخ البداية.'))

    def _is_current(self):
        self.ensure_one()
        today = date.today()
        return self.date_from <= today <= self.date_to


class LoyaltyPointTransaction(models.Model):
    _inherit = 'loyalty.point.transaction'

    promotion_id = fields.Many2one('loyalty.promotion', string='حملة ترويجية', ondelete='set null', readonly=True)
