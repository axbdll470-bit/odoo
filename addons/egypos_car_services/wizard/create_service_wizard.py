# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import UserError


class CreateServiceWizard(models.TransientModel):
    _name = 'create.service.wizard'
    _description = 'Create Service Wizard'

    vehicle_id = fields.Many2one('workshop.vehicle', string='Vehicle', readonly=True, 
                                 compute='_compute_vehicle_id', store=True)
    partner_id = fields.Many2one('res.partner', string='Car Owner', required=True)
    
    # Add a selection field for choosing vehicle while keeping vehicle_id readonly for other uses
    vehicle_selection_id = fields.Many2one('workshop.vehicle', string='Select Vehicle', required=True,
                                         domain="[('owner_id', '=', partner_id), ('state', '=', 'active')]")
    
    service_date = fields.Date(string='Service Date', default=fields.Date.today, required=True)
    odometer_reading = fields.Float(string='Odometer Reading (km)', required=True)
    visit_reason = fields.Char(string='Visit Reason', required=True,
                               help='Short description of the problem reported by the customer.')
    technician_id = fields.Many2one('hr.employee', string='Technician', required=True,
                                    help='Assign the employee responsible for this service.')
    apply_maintenance_rule = fields.Boolean(string='Apply Maintenance Rule', default=False,
                                             help='Automatically apply products and checklist from maintenance rules')
    maintenance_rule_id = fields.Many2one('car.maintenance.rule', string='Maintenance Rule',
                                           help='Select specific maintenance rule to apply')

    @api.depends('vehicle_selection_id')
    def _compute_vehicle_id(self):
        """Compute vehicle_id from selection"""
        for wizard in self:
            wizard.vehicle_id = wizard.vehicle_selection_id

    @api.onchange('vehicle_selection_id')
    def _onchange_vehicle_selection(self):
        """Auto-fill partner and odometer when vehicle is selected"""
        if self.vehicle_selection_id:
            self.partner_id = self.vehicle_selection_id.owner_id
            self.odometer_reading = self.vehicle_selection_id.odometer

            # Suggest maintenance rule based on odometer
            if self.apply_maintenance_rule:
                rules = self.env['car.maintenance.rule'].search([('active', '=', True)], order='km_interval')
                for rule in rules:
                    next_service_km = self.vehicle_selection_id.last_service_odometer + rule.km_interval if self.vehicle_selection_id.last_service_odometer else rule.km_interval
                    # If current odometer is near the service interval
                    if abs(self.odometer_reading - next_service_km) < 500:  # Within 500 km
                        self.maintenance_rule_id = rule
                        break

    @api.onchange('vehicle_id')
    def _onchange_vehicle_id(self):
        """Auto-fill partner and odometer"""
        if self.vehicle_id:
            # Only update if vehicle_selection_id is not already set to avoid recursion
            if not self.vehicle_selection_id:
                self.vehicle_selection_id = self.vehicle_id
            self.partner_id = self.vehicle_id.owner_id
            self.odometer_reading = self.vehicle_id.odometer

            # Suggest maintenance rule based on odometer
            if self.apply_maintenance_rule:
                rules = self.env['car.maintenance.rule'].search([('active', '=', True)], order='km_interval')
                for rule in rules:
                    next_service_km = self.vehicle_id.last_service_odometer + rule.km_interval if self.vehicle_id.last_service_odometer else rule.km_interval
                    # If current odometer is near the service interval
                    if abs(self.odometer_reading - next_service_km) < 500:  # Within 500 km
                        self.maintenance_rule_id = rule
                        break

    def action_create_service(self):
        """Create service record"""
        self.ensure_one()

        # Create service
        service_vals = {
            'vehicle_id': self.vehicle_id.id,
            'partner_id': self.partner_id.id,
            'service_date': self.service_date,
            'odometer_reading': self.odometer_reading,
            'visit_reason': self.visit_reason,
            'technician_id': self.technician_id.id,
        }

        # Add maintenance rule to service if selected
        if self.apply_maintenance_rule and self.maintenance_rule_id:
            service_vals['maintenance_rule_id'] = self.maintenance_rule_id.id

        service = self.env['car.service'].create(service_vals)

        # Apply maintenance rule if selected (auto-add products and checklist)
        if self.apply_maintenance_rule and self.maintenance_rule_id:
            self.maintenance_rule_id.apply_rule_to_service(service)

        # Return action to open the created service
        return {
            'name': _('Car Service'),
            'type': 'ir.actions.act_window',
            'res_model': 'car.service',
            'res_id': service.id,
            'view_mode': 'form',
            'target': 'current',
        }
