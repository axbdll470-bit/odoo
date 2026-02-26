# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api


class WorkshopVehicleOilGuide(models.Model):
    _name = 'workshop.vehicle.oil.guide'
    _description = 'Vehicle Engine Oil Guide'
    _order = 'brand_id, vehicle_model_id, year_from desc, engine_type'
    _rec_name = 'display_name'

    active = fields.Boolean(string='Active', default=True)
    vehicle_model_id = fields.Many2one(
        'workshop.vehicle.model',
        string='Vehicle Model',
        required=True,
        ondelete='cascade',
        index=True,
    )
    brand_id = fields.Many2one(
        'workshop.vehicle.brand',
        string='Brand',
        related='vehicle_model_id.brand_id',
        store=True,
        readonly=True,
        index=True,
    )
    year_from = fields.Integer(string='Year From', required=True, index=True)
    year_to = fields.Integer(string='Year To', required=True, index=True)
    engine_type = fields.Char(string='Engine Type', required=True, help='Example: 1.6L, 2.0L')
    engine_oil_qty = fields.Float(string='Engine Oil Qty (L)', required=True, digits=(16, 2))
    recommended_oil_type = fields.Char(string='Recommended Oil Type', required=True, help='Example: 5W-30, 0W-20')
    oil_qty_with_filter = fields.Float(string='Oil Qty With Filter (L)', required=True, digits=(16, 2))
    notes = fields.Text(string='Notes')
    display_name = fields.Char(string='Display Name', compute='_compute_display_name', store=True)

    _sql_constraints = [
        ('year_range_valid', 'CHECK(year_from <= year_to)', 'Year From must be less than or equal to Year To.'),
        ('engine_oil_qty_positive', 'CHECK(engine_oil_qty >= 0)', 'Engine oil quantity must be positive.'),
        ('oil_qty_filter_positive', 'CHECK(oil_qty_with_filter >= 0)', 'Oil quantity with filter must be positive.'),
        (
            'vehicle_engine_year_unique',
            'unique(vehicle_model_id, year_from, year_to, engine_type)',
            'This vehicle model, year range, and engine type already exists.',
        ),
    ]

    @api.depends('vehicle_model_id.display_name', 'year_from', 'year_to', 'engine_type')
    def _compute_display_name(self):
        for record in self:
            model_name = record.vehicle_model_id.display_name or ''
            record.display_name = f'{model_name} ({record.year_from}-{record.year_to}) {record.engine_type}'.strip()

    @api.model
    def get_oil_dashboard_data(self, brand_id=False, oil_type=False, limit=80):
        domain = [('active', '=', True)]

        if brand_id:
            domain.append(('brand_id', '=', int(brand_id)))
        if oil_type:
            domain.append(('recommended_oil_type', '=', oil_type))

        records = self.search(domain, order='brand_id, vehicle_model_id, year_from desc, engine_type', limit=limit)
        all_records = self.search(domain)

        brands = self.env['workshop.vehicle.brand'].search([('active', '=', True)], order='name')
        all_active = self.search([('active', '=', True)])

        oil_type_stats = {}
        for rec in all_records:
            key = rec.recommended_oil_type or 'N/A'
            oil_type_stats[key] = oil_type_stats.get(key, 0) + 1

        rows = []
        for rec in records:
            rows.append({
                'id': rec.id,
                'brand_name': rec.brand_id.name or '',
                'model_name': rec.vehicle_model_id.display_name or rec.vehicle_model_id.name or '',
                'year_from': rec.year_from,
                'year_to': rec.year_to,
                'engine_type': rec.engine_type,
                'engine_oil_qty': rec.engine_oil_qty,
                'recommended_oil_type': rec.recommended_oil_type,
                'oil_qty_with_filter': rec.oil_qty_with_filter,
                'notes': rec.notes or '',
            })

        return {
            'kpis': {
                'total_entries': len(all_records),
                'total_brands': len(all_records.mapped('brand_id')),
                'total_models': len(all_records.mapped('vehicle_model_id')),
                'avg_engine_oil_qty': (sum(all_records.mapped('engine_oil_qty')) / len(all_records)) if all_records else 0.0,
                'avg_with_filter_qty': (sum(all_records.mapped('oil_qty_with_filter')) / len(all_records)) if all_records else 0.0,
            },
            'filters': {
                'brands': [{'id': b.id, 'name': b.name} for b in brands],
                'oil_types': sorted(list(set([value for value in all_active.mapped('recommended_oil_type') if value]))),
            },
            'oil_type_stats': [
                {'name': key, 'count': oil_type_stats[key]}
                for key in sorted(oil_type_stats.keys(), key=lambda k: oil_type_stats[k], reverse=True)
            ],
            'rows': rows,
            'total_rows': len(all_records),
        }
