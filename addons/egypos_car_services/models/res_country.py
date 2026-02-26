# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models


class ResCountry(models.Model):
    _inherit = 'res.country'

    egypos_active = fields.Boolean(string='Active', default=False, index=True)

    @api.model
    def _egypos_init_country_active(self):
        param = self.env['ir.config_parameter'].sudo()
        if param.get_param('egypos_car_services.country_active_initialized'):
            return

        self.search([]).write({'egypos_active': False})
        param.set_param('egypos_car_services.country_active_initialized', '1')
