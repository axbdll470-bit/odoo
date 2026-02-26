# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _


class WorkshopVehicleModel(models.Model):
    _name = 'workshop.vehicle.model'
    _description = 'Vehicle Model'
    _order = 'brand_id, name'

    name = fields.Char(string='Model Name', required=True, index=True, translate=True)
    brand_id = fields.Many2one('workshop.vehicle.brand', string='Brand', required=True, ondelete='cascade', index=True)
    vehicle_type = fields.Selection([
        ('sedan', 'Sedan'),
        ('hatchback', 'Hatchback'),
        ('suv', 'SUV'),
        ('truck', 'Truck'),
        ('van', 'Van'),
        ('coupe', 'Coupe'),
        ('convertible', 'Convertible'),
        ('wagon', 'Wagon'),
        ('minivan', 'Minivan'),
        ('sports', 'Sports Car'),
    ], string='Vehicle Type', index=True)

    year_from = fields.Integer(string='Year From', help='First production year')
    year_to = fields.Integer(string='Year To', help='Last production year (leave empty if still in production)')

    engine_types = fields.Selection([
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('hybrid', 'Hybrid'),
        ('electric', 'Electric'),
        ('lpg', 'LPG'),
        ('cng', 'CNG'),
    ], string='Primary Engine Type')

    active = fields.Boolean(string='Active', default=True)
    description = fields.Text(string='Description', translate=True)

    # Statistics
    vehicle_count = fields.Integer(string='Vehicles', compute='_compute_vehicle_count')

    # One2many relations
    vehicle_ids = fields.One2many('workshop.vehicle', 'model_id', string='Vehicles')

    # Display name
    display_name = fields.Char(string='Display Name', compute='_compute_display_name', store=True)

    _sql_constraints = [
        ('brand_model_unique', 'unique(brand_id, name)', 'Model name must be unique per brand!'),
    ]

    @api.depends('name', 'brand_id.name')
    def _compute_display_name(self):
        for model in self:
            if model.brand_id:
                model.display_name = f"{model.brand_id.name} {model.name}"
            else:
                model.display_name = model.name

    @api.depends('vehicle_ids')
    def _compute_vehicle_count(self):
        for model in self:
            model.vehicle_count = len(model.vehicle_ids)
