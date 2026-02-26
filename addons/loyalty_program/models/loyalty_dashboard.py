# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import date, timedelta


class LoyaltyDashboard(models.Model):
    _name = 'loyalty.dashboard'
    _description = 'لوحة تحكم الولاء'

    program_id = fields.Many2one('loyalty.program', string='برنامج الولاء', required=True, ondelete='cascade')
    date_from = fields.Date(string='من تاريخ', default=lambda s: date.today() - timedelta(days=30))
    date_to = fields.Date(string='إلى تاريخ', default=fields.Date.context_today)

    total_points_earned = fields.Float(string='إجمالي النقاط المكتسبة', compute='_compute_stats')
    total_points_redeemed = fields.Float(string='إجمالي النقاط المستبدلة', compute='_compute_stats')
    total_transactions = fields.Integer(string='عدد الحركات', compute='_compute_stats')
    total_redemptions = fields.Integer(string='عدد عمليات الاستبدال', compute='_compute_stats')
    active_customers_count = fields.Integer(string='عملاء نشطون (حركة في الفترة)', compute='_compute_stats')

    @api.depends('program_id', 'date_from', 'date_to')
    def _compute_stats(self):
        Transaction = self.env['loyalty.point.transaction']
        Redemption = self.env['loyalty.redemption']
        for d in self:
            if not d.program_id:
                d.update({
                    'total_points_earned': 0, 'total_points_redeemed': 0,
                    'total_transactions': 0, 'total_redemptions': 0, 'active_customers_count': 0,
                })
                continue
            domain = [
                ('program_id', '=', d.program_id.id),
                ('state', '=', 'done'),
                ('create_date', '>=', d.date_from),
                ('create_date', '<=', d.date_to),
            ]
            earned = Transaction.read_group(
                domain + [('points', '>', 0)], ['points'], []
            )
            redeemed = Transaction.read_group(
                domain + [('points', '<', 0)], ['points'], []
            )
            d.total_points_earned = earned[0]['points'] if earned else 0
            d.total_points_redeemed = abs((redeemed[0]['points'] if redeemed else 0))
            d.total_transactions = Transaction.search_count(domain)
            d.total_redemptions = Redemption.search_count([
                ('reward_id.program_id', '=', d.program_id.id),
                ('state', '=', 'done'),
                ('create_date', '>=', d.date_from),
                ('create_date', '<=', d.date_to),
            ])
            d.active_customers_count = len(Transaction.read_group(domain, ['partner_id'], ['partner_id']) or [])
