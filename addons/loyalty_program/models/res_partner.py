# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    loyalty_points_balance = fields.Float(
        string='رصيد النقاط',
        compute='_compute_loyalty_points_balance',
        store=False,
        help='إجمالي النقاط المكتسبة مطروحاً منها المستبدلة'
    )
    loyalty_points_total_earned = fields.Float(
        string='إجمالي النقاط المكتسبة',
        compute='_compute_loyalty_points_totals',
        store=False,
        help='مجموع كل النقاط التي اكتسبها العميل (الكلي)'
    )
    loyalty_points_total_used = fields.Float(
        string='النقاط المستخدمة',
        compute='_compute_loyalty_points_totals',
        store=False,
        help='مجموع النقاط المستبدلة أو المستخدمة'
    )
    loyalty_tier_id = fields.Many2one(
        'loyalty.tier',
        string='مستوى الولاء',
        compute='_compute_loyalty_tier',
        store=False,
        help='المستوى المحسوب من إجمالي النقاط في برنامج الولاء النشط'
    )
    loyalty_transaction_ids = fields.One2many(
        'loyalty.point.transaction',
        'partner_id',
        string='حركات النقاط',
        readonly=True
    )
    loyalty_redemption_ids = fields.One2many(
        'loyalty.redemption',
        'partner_id',
        string='عمليات الاستبدال',
        readonly=True
    )

    @api.depends()
    def _compute_loyalty_points_balance(self):
        Transaction = self.env['loyalty.point.transaction']
        for partner in self:
            program = self.env['loyalty.program'].get_active_program(partner.company_id or self.env.company)
            if program:
                partner.loyalty_points_balance = Transaction.get_partner_balance(partner.id, program.id)
            else:
                partner.loyalty_points_balance = 0.0

    @api.depends()
    def _compute_loyalty_points_totals(self):
        Transaction = self.env['loyalty.point.transaction']
        for partner in self:
            program = self.env['loyalty.program'].get_active_program(partner.company_id or self.env.company)
            if program:
                totals = Transaction.get_partner_totals(partner.id, program.id)
                partner.loyalty_points_total_earned = totals['total_earned']
                partner.loyalty_points_total_used = totals['total_used']
            else:
                partner.loyalty_points_total_earned = 0.0
                partner.loyalty_points_total_used = 0.0

    @api.depends()
    def _compute_loyalty_tier(self):
        Transaction = self.env['loyalty.point.transaction']
        for partner in self:
            program = self.env['loyalty.program'].get_active_program(partner.company_id or self.env.company)
            tier = self.env['loyalty.tier']
            if program:
                balance = Transaction.get_partner_balance(partner.id, program.id)
                tiers = program.tier_ids.filtered(lambda t: t.active and t.min_points <= balance).sorted('min_points', reverse=True)
                tier = tiers[:1] if tiers else tier
            partner.loyalty_tier_id = tier
