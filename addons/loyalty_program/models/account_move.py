# -*- coding: utf-8 -*-
from odoo import models, fields, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    loyalty_points_balance = fields.Float(
        string='رصيد النقاط (متبقي)',
        compute='_compute_loyalty_points',
        store=False,
    )
    loyalty_points_total_earned = fields.Float(
        string='إجمالي النقاط (كلي)',
        compute='_compute_loyalty_points',
        store=False,
    )
    loyalty_points_total_used = fields.Float(
        string='النقاط المستخدمة',
        compute='_compute_loyalty_points',
        store=False,
    )

    @api.depends('partner_id')
    def _compute_loyalty_points(self):
        Transaction = self.env['loyalty.point.transaction']
        Program = self.env['loyalty.program']
        for move in self:
            if move.partner_id and move.move_type in ('out_invoice', 'out_refund', 'out_receipt'):
                partner = move.partner_id.commercial_partner_id
                program = Program.get_active_program(move.company_id)
                if program:
                    totals = Transaction.get_partner_totals(partner.id, program.id)
                    move.loyalty_points_balance = totals['balance']
                    move.loyalty_points_total_earned = totals['total_earned']
                    move.loyalty_points_total_used = totals['total_used']
                else:
                    move.loyalty_points_balance = 0.0
                    move.loyalty_points_total_earned = 0.0
                    move.loyalty_points_total_used = 0.0
            else:
                move.loyalty_points_balance = 0.0
                move.loyalty_points_total_earned = 0.0
                move.loyalty_points_total_used = 0.0
