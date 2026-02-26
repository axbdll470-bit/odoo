# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields


class StockMove(models.Model):
    _inherit = 'stock.move'

    # Link back to car service line (optional, for tracking)
    car_service_line_id = fields.Many2one(
        'car.service.line',
        string='Car Service Line',
        readonly=True,
        index=True,
        help='Car service line that originated this stock move'
    )