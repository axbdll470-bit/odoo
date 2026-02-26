# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class LoyaltyPointTransaction(models.Model):
    _name = 'loyalty.point.transaction'
    _description = 'حركة نقاط الولاء'
    _order = 'create_date desc, id desc'

    partner_id = fields.Many2one('res.partner', string='العميل', required=True, ondelete='cascade', index=True)
    program_id = fields.Many2one('loyalty.program', string='برنامج الولاء', required=True, ondelete='restrict')
    points = fields.Float(string='النقاط', required=True, help='موجب = إضافة، سالب = خصم')
    type = fields.Selection([
        ('earn_sale', 'مكسب من مبيعات'),
        ('earn_service', 'مكسب من خدمة'),
        ('redeem', 'استبدال'),
        ('adjust', 'تعديل يدوي'),
        ('expire', 'انتهاء صلاحية'),
    ], string='النوع', required=True, default='earn_sale')
    state = fields.Selection([('draft', 'مسودة'), ('done', 'منفذ'), ('cancel', 'ملغي')], string='الحالة', default='done', required=True)
    # مرجع (أمر بيع، خدمة، أو مكافأة)
    ref_sale_order_id = fields.Many2one('sale.order', string='أمر البيع', ondelete='set null')
    ref_car_service_id = fields.Many2one('car.service', string='خدمة السيارات', ondelete='set null')
    ref_redemption_id = fields.Many2one('loyalty.redemption', string='استبدال', ondelete='set null')
    note = fields.Char(string='ملاحظة')

    @api.constrains('points')
    def _check_points(self):
        for t in self:
            if t.type == 'redeem' and t.points > 0:
                raise ValidationError(_('نقاط الاستبدال يجب أن تكون سالبة.'))

    def _get_balance_domain(self, partner_id, program_id):
        return [
            ('partner_id', '=', partner_id),
            ('program_id', '=', program_id),
            ('state', '=', 'done'),
        ]

    @api.model
    def get_partner_balance(self, partner_id, program_id):
        domain = self._get_balance_domain(partner_id, program_id)
        res = self.read_group(domain, ['points'], [])
        return res[0]['points'] if res else 0.0

    @api.model
    def get_partner_totals(self, partner_id, program_id):
        """إرجاع الكلي (المكتسب)، المستخدم (المستبدل)، والمتبقي (الرصيد)."""
        domain = self._get_balance_domain(partner_id, program_id)
        balance = self.get_partner_balance(partner_id, program_id)
        # إجمالي المكتسب = مجموع الحركات الموجبة
        earned_domain = domain + [('points', '>', 0)]
        earned_res = self.read_group(earned_domain, ['points'], [])
        total_earned = earned_res[0]['points'] if earned_res else 0.0
        # المستخدم = إجمالي المكتسب - الرصيد (أو مجموع القيم السالبة)
        total_used = max(0.0, total_earned - balance)
        return {
            'total_earned': total_earned,
            'total_used': total_used,
            'balance': balance,
        }
