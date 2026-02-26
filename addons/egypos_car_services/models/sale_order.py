# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    service_id = fields.Many2one('car.service', string='Car Service', readonly=True, copy=False)
    vehicle_id = fields.Many2one('workshop.vehicle', string='Vehicle', related='service_id.vehicle_id', store=True, readonly=True)
    service_count = fields.Integer(string='Service Count', compute='_compute_service_count')

    # Computed totals by line type (for reports)
    labor_total = fields.Monetary(string='Labor Total', compute='_compute_line_type_totals', currency_field='currency_id')
    parts_total = fields.Monetary(string='Parts Total', compute='_compute_line_type_totals', currency_field='currency_id')
    service_total = fields.Monetary(string='Service Total', compute='_compute_line_type_totals', currency_field='currency_id')

    @api.depends('service_id')
    def _compute_service_count(self):
        """Compute number of related car services (0 or 1)"""
        for order in self:
            order.service_count = 1 if order.service_id else 0

    @api.depends('order_line.service_line_type', 'order_line.price_total')
    def _compute_line_type_totals(self):
        """Compute totals by service line type for reports"""
        for order in self:
            labor_total = 0.0
            parts_total = 0.0
            service_total = 0.0

            for line in order.order_line:
                if line.service_line_type == 'labor':
                    labor_total += line.price_total
                elif line.service_line_type == 'parts':
                    parts_total += line.price_total
                elif line.service_line_type == 'service':
                    service_total += line.price_total

            order.labor_total = labor_total
            order.parts_total = parts_total
            order.service_total = service_total

    def action_view_car_service(self):
        """Open the related car service record"""
        self.ensure_one()
        if not self.service_id:
            return

        return {
            'name': _('Car Service'),
            'type': 'ir.actions.act_window',
            'res_model': 'car.service',
            'res_id': self.service_id.id,
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'current',
        }

    def _prepare_invoice(self):
        """Add service reference to invoice"""
        invoice_vals = super()._prepare_invoice()
        if self.service_id:
            invoice_vals['ref'] = self.service_id.name
        return invoice_vals

    def action_print_car_service_quotation(self):
        """Print car service quotation instead of regular sale order"""
        self.ensure_one()
        
        if not self.service_id:
            # Fallback to regular sale order report if no service
            return self.env.ref('sale.action_report_saleorder').report_action(self)
            
        # Return custom car service quotation report
        return self.env.ref('egypos_car_services.action_report_car_service_sale_order').report_action(self)

    def action_create_invoice_from_service(self):
        """Create invoice directly from car service sale order without wizard"""
        self.ensure_one()
        
        if not self.service_id:
            raise UserError(_('This sale order is not linked to a car service.'))
            
        if self.invoice_status != 'to invoice':
            raise UserError(_('This sale order is not ready for invoicing.'))

        # Create invoice directly (no wizard)
        invoice = self._create_invoices()

        if not invoice:
            raise UserError(_('No invoice was created. Make sure the sale order has products to invoice.'))

        # Return action to view the created invoice
        return {
            'name': _('Invoice Created'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': invoice.id,
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'current',
            'context': {
                'default_move_type': 'out_invoice',
            }
        }

    # Removed action_create_invoice_direct method - using standard Odoo invoice creation
    # The car service will handle direct invoice creation through action_create_invoice


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    service_line_type = fields.Selection([
        ('labor', 'External'),
        ('parts', 'Parts'),
        ('service', 'Service'),
    ], string='Service Type', copy=False, help='Type of service line (from car service)')
