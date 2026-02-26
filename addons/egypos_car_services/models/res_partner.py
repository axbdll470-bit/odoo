# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # Vendor reference
    vendor_reference = fields.Char(string='Vendor Reference', copy=False, tracking=True)

    # Vehicle tracking
    vehicle_ids = fields.One2many('workshop.vehicle', 'owner_id', string='Vehicles')
    vehicle_count = fields.Integer(string='Vehicle Count', compute='_compute_vehicle_count', store=True)

    # Service tracking
    service_ids = fields.One2many('car.service', 'partner_id', string='Services')
    service_count = fields.Integer(string='Service Count', compute='_compute_service_count', store=True)
    total_service_revenue = fields.Monetary(string='Total Service Revenue',
                                            compute='_compute_service_revenue',
                                            currency_field='currency_id',
                                            store=True)

    # Vehicles due for service
    vehicles_due_service_count = fields.Integer(string='Vehicles Due Service',
                                                 compute='_compute_vehicles_due_service')

    @api.depends('vehicle_ids')
    def _compute_vehicle_count(self):
        for partner in self:
            partner.vehicle_count = len(partner.vehicle_ids)

    @api.depends('service_ids', 'service_ids.state')
    def _compute_service_count(self):
        for partner in self:
            partner.service_count = len(partner.service_ids.filtered(lambda s: s.state != 'cancel'))

    @api.depends('service_ids', 'service_ids.total_cost', 'service_ids.state')
    def _compute_service_revenue(self):
        for partner in self:
            completed_services = partner.service_ids.filtered(lambda s: s.state == 'done')
            partner.total_service_revenue = sum(completed_services.mapped('total_cost'))

    def _compute_vehicles_due_service(self):
        """Compute number of vehicles that need service"""
        for partner in self:
            partner.vehicles_due_service_count = len(partner.vehicle_ids.filtered('service_due'))

    def action_view_vehicles(self):
        """View all vehicles owned by this partner"""
        self.ensure_one()
        return {
            'name': _('Vehicles - %s', self.name),
            'type': 'ir.actions.act_window',
            'res_model': 'workshop.vehicle',
            'view_mode': 'list,kanban,form',
            'domain': [('owner_id', '=', self.id)],
            'context': {
                'default_owner_id': self.id,
                'search_default_active': 1,
            },
        }

    def action_view_services(self):
        """View all services for this partner's vehicles"""
        self.ensure_one()
        return {
            'name': _('Services - %s', self.name),
            'type': 'ir.actions.act_window',
            'res_model': 'car.service',
            'view_mode': 'list,kanban,form',
            'domain': [('partner_id', '=', self.id)],
            'context': {
                'default_partner_id': self.id,
                'search_default_this_month': 1,
            },
        }

    def action_create_vehicle(self):
        """Quick create a new vehicle for this partner"""
        self.ensure_one()
        return {
            'name': _('Register Vehicle - %s', self.name),
            'type': 'ir.actions.act_window',
            'res_model': 'workshop.vehicle',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_owner_id': self.id,
                'dialog_size': 'extra-large',
            },
        }

    def action_create_service(self):
        """Quick create a new service for this partner"""
        self.ensure_one()
        # If partner has vehicles, open service wizard
        if self.vehicle_ids:
            context = {
                'default_partner_id': self.id,
            }
            # If partner has only one vehicle, pre-select it
            active_vehicles = self.vehicle_ids.filtered(lambda v: v.state == 'active')
            if len(active_vehicles) == 1:
                context.update({
                    'default_vehicle_selection_id': active_vehicles.id,
                })
            
            return {
                'name': _('Create Service - %s', self.name),
                'type': 'ir.actions.act_window',
                'res_model': 'create.service.wizard',
                'view_mode': 'form',
                'target': 'new',
                'context': context,
            }
        else:
            # If no vehicles, show warning and suggest creating vehicle first
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('No Vehicles'),
                    'message': _('This customer has no vehicles registered. Please register a vehicle first.'),
                    'type': 'warning',
                    'sticky': False,
                    'next': {'type': 'ir.actions.act_window_close'},
                }
            }

    def action_view_vehicles_due_service(self):
        """View vehicles that are due for service"""
        self.ensure_one()
        return {
            'name': _('Vehicles Due Service - %s', self.name),
            'type': 'ir.actions.act_window',
            'res_model': 'workshop.vehicle',
            'view_mode': 'list,form',
            'domain': [('owner_id', '=', self.id), ('service_due', '=', True)],
            'context': {
                'default_owner_id': self.id,
            },
        }
    def name_search(self, name='', args=None, operator='ilike', limit=100):
        args = args or []
        domain = []
        mobile_supported = 'mobile' in self._fields
        if name:
            if mobile_supported:
                 domain = ['|', '|', ('name', operator, name), ('phone', operator, name), ('mobile', operator, name)]
            else:
                domain = ['|', ('name', operator, name), ('phone', operator, name)]
        partners = self.search(domain + args, limit=limit)
        return partners.name_get()

    def name_get(self):
        return [(partner.id, partner.display_name or '') for partner in self]

    @api.model
    @api.readonly
    def web_name_search(self, name, specification, domain=None, operator='ilike', limit=100):
        """Inject phone into dropdown suggestions only."""
        result = super(ResPartner, self).web_name_search(name, specification, domain=domain, operator=operator, limit=limit)
        if not self.env.context.get('show_phone_in_name_search'):
            return result

        mobile_supported = 'mobile' in self._fields
        for rec in result:
            if isinstance(rec, dict):
                partner = self.browse(rec['id'])
                contact = partner.phone or (mobile_supported and partner.mobile)
                if contact:
                    rec['__formatted_display_name'] = f"{partner.display_name} - {contact}"
        return result
