# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LoyaltyReward(models.Model):
    _name = 'loyalty.reward'
    _description = 'مكافأة الولاء (عرض / خدمة مجانية)'

    name = fields.Char(string='اسم المكافأة', required=True, translate=True)
    program_id = fields.Many2one('loyalty.program', string='برنامج الولاء', required=True, ondelete='cascade')
    active = fields.Boolean(string='نشط', default=True)
    points_required = fields.Float(string='النقاط المطلوبة', required=True)
    reward_type = fields.Selection([
        ('discount_percent', 'خصم نسبة مئوية'),
        ('free_service', 'خدمة مجانية'),
        ('free_product', 'منتج مجاني'),
    ], string='نوع المكافأة', required=True, default='discount_percent')
    discount_percent = fields.Float(string='نسبة الخصم %', default=0)
    product_id = fields.Many2one('product.product', string='المنتج المجاني', ondelete='set null')
    service_product_id = fields.Many2one('product.product', string='الخدمة المجانية', ondelete='set null', domain=[('type', '=', 'service')])
    description = fields.Text(string='الوصف', translate=True)
    redemption_ids = fields.One2many('loyalty.redemption', 'reward_id', string='عمليات الاستبدال')

    @api.constrains('points_required', 'reward_type', 'discount_percent', 'product_id', 'service_product_id')
    def _check_reward(self):
        for r in self:
            if r.points_required <= 0:
                raise ValidationError(_('النقاط المطلوبة يجب أن تكون أكبر من صفر.'))
            if r.reward_type == 'discount_percent' and (r.discount_percent <= 0 or r.discount_percent > 100):
                raise ValidationError(_('نسبة الخصم يجب أن تكون بين 1 و 100.'))
            if r.reward_type == 'free_product' and not r.product_id:
                raise ValidationError(_('يجب تحديد المنتج المجاني.'))
            if r.reward_type == 'free_service' and not r.service_product_id:
                raise ValidationError(_('يجب تحديد الخدمة المجانية.'))
