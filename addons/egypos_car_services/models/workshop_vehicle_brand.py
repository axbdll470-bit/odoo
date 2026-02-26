# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _


class WorkshopVehicleBrand(models.Model):
    _name = 'workshop.vehicle.brand'
    _description = 'Vehicle Brand'
    _order = 'name'

    name = fields.Char(string='Brand Name', required=True, index=True, translate=True)
    logo = fields.Binary(string='Logo', attachment=True)
    country_id = fields.Many2one('res.country', string='Country of Origin')
    active = fields.Boolean(string='Active', default=True)
    description = fields.Text(string='Description', translate=True)

    # Statistics
    model_count = fields.Integer(string='Models', compute='_compute_model_count')
    vehicle_count = fields.Integer(string='Vehicles', compute='_compute_vehicle_count')

    # One2many relations
    model_ids = fields.One2many('workshop.vehicle.model', 'brand_id', string='Models')
    vehicle_ids = fields.One2many('workshop.vehicle', 'brand_id', string='Vehicles')

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Brand name must be unique!'),
    ]

    @api.depends('model_ids')
    def _compute_model_count(self):
        for brand in self:
            brand.model_count = len(brand.model_ids)

    @api.depends('vehicle_ids')
    def _compute_vehicle_count(self):
        for brand in self:
            brand.vehicle_count = len(brand.vehicle_ids)
