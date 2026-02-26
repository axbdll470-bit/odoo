# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _


class ServiceChecklist(models.Model):
    _name = 'service.checklist'
    _description = 'Service Checklist Item'
    _order = 'sequence, id'

    sequence = fields.Integer(string='Sequence', default=10)
    service_id = fields.Many2one('car.service', string='Service', required=True, ondelete='cascade')
    name = fields.Char(string='Check Item', required=True)
    description = fields.Text(string='Description')
    is_checked = fields.Boolean(string='Checked', default=False)
    result = fields.Selection([
        ('ok', 'OK'),
        ('warning', 'Needs Attention'),
        ('critical', 'Critical'),
        ('replaced', 'Replaced'),
    ], string='Result')
    notes = fields.Text(string='Notes')

    @api.onchange('is_checked')
    def _onchange_is_checked(self):
        """Auto-set result to OK when checked"""
        if self.is_checked and not self.result:
            self.result = 'ok'
