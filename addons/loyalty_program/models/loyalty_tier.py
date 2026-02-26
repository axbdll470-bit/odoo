# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LoyaltyTier(models.Model):
    _name = 'loyalty.tier'
    _description = 'مستوى ولاء (فئة العميل)'
    _order = 'sequence, min_points'

    name = fields.Char(string='اسم المستوى', required=True, translate=True)
    program_id = fields.Many2one('loyalty.program', string='برنامج الولاء', required=True, ondelete='cascade')
    sequence = fields.Integer(string='الترتيب', default=10)
    min_points = fields.Float(string='الحد الأدنى للنقاط', default=0, help='العميل يصل لهذا المستوى عندما يتجاوز إجمالي نقاطه هذا الحد')
    points_multiplier = fields.Float(string='مضاعف النقاط', default=1.0, help='مثال: 1.2 = عميل هذا المستوى يكسب 20%% نقاط إضافية')
    active = fields.Boolean(default=True)
    description = fields.Text(string='الوصف', translate=True)

    _sql_constraints = [
        ('min_points_positive', 'CHECK (min_points >= 0)', 'الحد الأدنى للنقاط لا يمكن أن يكون سالباً.'),
    ]

    @api.constrains('min_points', 'program_id')
    def _check_unique_min_points(self):
        for t in self:
            if self.search_count([
                ('program_id', '=', t.program_id.id),
                ('min_points', '=', t.min_points),
                ('id', '!=', t.id),
            ]):
                raise ValidationError(_('يوجد بالفعل مستوى بنفس الحد الأدنى للنقاط في هذا البرنامج.'))


class LoyaltyProgram(models.Model):
    _inherit = 'loyalty.program'

    tier_ids = fields.One2many('loyalty.tier', 'program_id', string='مستويات الولاء')
    promotion_ids = fields.One2many('loyalty.promotion', 'program_id', string='الحملات الترويجية')

    def _get_points_multiplier_for_partner(self, partner_id):
        """ يُرجع مضاعف النقاط للعميل حسب مستواه (والموسم إن وُجد). """
        partner = self.env['res.partner'].browse(partner_id)
        multiplier = 1.0
        tier = partner.loyalty_tier_id
        if tier and tier.program_id == self and tier.points_multiplier:
            multiplier = tier.points_multiplier
        # تطبيق حملة نشطة (أول حملة تطابق التاريخ)
        for promo in self.promotion_ids:
            if promo.active and promo._is_current():
                multiplier *= promo.points_multiplier
                break
        return multiplier
