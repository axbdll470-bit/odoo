# -*- coding: utf-8 -*-
from odoo import models, fields, api


class LoyaltyProgram(models.Model):
    _name = 'loyalty.program'
    _description = 'برنامج الولاء'

    name = fields.Char(string='اسم البرنامج', required=True, translate=True)
    active = fields.Boolean(string='نشط', default=True)
    company_id = fields.Many2one('res.company', string='الشركة', default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency', related='company_id.currency_id', string='العملة')
    # نقاط لكل وحدة عملة (مثلاً 1 نقطة لكل 1 ريال)
    points_per_currency = fields.Float(string='نقاط لكل وحدة عملة', default=1.0, help='مثال: 1 = نقطة واحدة لكل 1 ريال مُنفق')
    # حد أدنى للمبلغ لاستحقاق النقاط (اختياري)
    min_amount_to_earn = fields.Monetary(string='الحد الأدنى للاستحقاق', default=0, currency_field='currency_id', help='الحد الأدنى للمبلغ المُنفق لاستحقاق النقاط')
    # تفعيل الربط مع خدمة السيارات
    earn_from_car_service = fields.Boolean(string='منح نقاط من خدمة السيارات', default=True)
    # تفعيل الربط مع المبيعات
    earn_from_sale = fields.Boolean(string='منح نقاط من المبيعات', default=True)

    transaction_ids = fields.One2many('loyalty.point.transaction', 'program_id', string='حركات النقاط')
    reward_ids = fields.One2many('loyalty.reward', 'program_id', string='المكافآت')

    @api.model
    def get_active_program(self, company=None):
        company = company or self.env.company
        return self.search([('company_id', '=', company.id), ('active', '=', True)], limit=1)
