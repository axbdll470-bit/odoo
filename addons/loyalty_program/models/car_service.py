# -*- coding: utf-8 -*-
from odoo import models, fields, api


class CarService(models.Model):
    _inherit = 'car.service'

    loyalty_points_earned = fields.Float(string='النقاط المكتسبة', readonly=True)
    loyalty_transaction_id = fields.Many2one('loyalty.point.transaction', string='حركة النقاط', readonly=True)

    def action_done(self):
        res = super().action_done()
        for service in self:
            if service.loyalty_transaction_id:
                continue
            program = self.env['loyalty.program'].get_active_program(service.company_id)
            if not program or not program.earn_from_car_service or not service.partner_id:
                continue
            amount = service.total_cost or 0
            if amount < (program.min_amount_to_earn or 0):
                continue
            points = amount * (program.points_per_currency or 0)
            if points <= 0:
                continue
            multiplier = program._get_points_multiplier_for_partner(service.partner_id.id)
            points = round(points * multiplier, 2)
            promo = program.promotion_ids.filtered(lambda p: p.active and p._is_current())[:1]
            tx = self.env['loyalty.point.transaction'].create({
                'partner_id': service.partner_id.id,
                'program_id': program.id,
                'points': points,
                'type': 'earn_service',
                'state': 'done',
                'ref_car_service_id': service.id,
                'promotion_id': promo.id if promo else False,
                'note': 'نقاط من إتمام الخدمة: %s' % service.name,
            })
            service.write({'loyalty_points_earned': points, 'loyalty_transaction_id': tx.id})
        return res
