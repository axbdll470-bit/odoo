# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _


class CarMaintenanceRule(models.Model):
    _name = 'car.maintenance.rule'
    _description = 'Automatic Maintenance Rule'
    _order = 'km_interval'

    name = fields.Char(string='Rule Name', required=True, translate=True)
    active = fields.Boolean(string='Active', default=True)
    km_interval = fields.Float(string='KM Interval', required=True, help='Service interval in kilometers (e.g., 10000 for 10,000 km)')
    description = fields.Text(string='Description', translate=True)

    # Auto-add products (services and parts)
    product_ids = fields.Many2many('product.product', string='Auto-add Products',
                                    help='Products/services that will be automatically added to service')

    # Checklist
    checklist_template_id = fields.Many2one('service.checklist.template', string='Checklist Template',
                                             help='Checklist that will be automatically loaded')

    # Notification
    notify_days_before = fields.Integer(string='Notify Days Before', default=7,
                                         help='Send notification X days before service is due')

    _sql_constraints = [
        ('km_interval_positive', 'CHECK(km_interval > 0)', 'KM interval must be positive!'),
    ]

    def apply_rule_to_service(self, service):
        """Apply this maintenance rule to a service record"""
        self.ensure_one()

        # Set checklist template if defined
        if self.checklist_template_id:
            service.checklist_template_id = self.checklist_template_id
            service._onchange_checklist_template()

        # Add products to service lines if defined
        if self.product_ids:
            # Get existing products in service lines to avoid duplicates
            existing_product_ids = service.service_line_ids.mapped('product_id').ids

            for product in self.product_ids:
                # Skip if product already exists in service lines
                if product.id in existing_product_ids:
                    continue

                # Create service line
                self.env['car.service.line'].create({
                    'service_id': service.id,
                    'product_id': product.id,
                    'name': product.display_name,
                    'quantity': 1,
                    'price_unit': product.list_price,
                    'tax_ids': [(6, 0, product.taxes_id.ids)],
                    'line_type': 'parts' if 'part' in product.categ_id.name.lower() else 'service',
                })

        return True

    @api.model
    def check_due_maintenance(self):
        """Cron job to check vehicles that need maintenance and create activities"""
        Vehicle = self.env['workshop.vehicle']
        vehicles = Vehicle.search([('state', '=', 'active')])

        for vehicle in vehicles:
            for rule in self.search([('active', '=', True)]):
                # Calculate when next service is due
                next_service_km = vehicle.last_service_odometer + rule.km_interval if vehicle.last_service_odometer else rule.km_interval

                # Check if service is approaching (within notification window)
                km_until_service = next_service_km - vehicle.odometer
                km_per_day = 50  # Average km per day (can be made configurable)
                days_until_service = km_until_service / km_per_day if km_per_day > 0 else 999

                # Create activity if service is due soon
                if 0 <= days_until_service <= rule.notify_days_before:
                    # Check if activity already exists
                    existing_activity = self.env['mail.activity'].search([
                        ('res_model', '=', 'workshop.vehicle'),
                        ('res_id', '=', vehicle.id),
                        ('summary', 'ilike', rule.name),
                    ], limit=1)

                    if not existing_activity:
                        self.env['mail.activity'].create({
                            'res_model': 'workshop.vehicle',
                            'res_id': vehicle.id,
                            'summary': _('Maintenance Due: %s') % rule.name,
                            'note': _('Vehicle %s (%s) is due for %s maintenance at %d km (currently at %d km)') % (
                                vehicle.name,
                                vehicle.plate_number,
                                rule.name,
                                next_service_km,
                                vehicle.odometer,
                            ),
                            'user_id': self.env.user.id,
                        })

        return True
