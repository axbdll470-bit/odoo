# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _


class AccountMove(models.Model):
    _inherit = 'account.move'

    # Link to car service (computed from sale orders)
    service_id = fields.Many2one('car.service', string='Car Service', compute='_compute_service_id', store=True)
    vehicle_id = fields.Many2one('workshop.vehicle', string='Vehicle', compute='_compute_service_id', store=True)

    # Computed totals by line type (for reports)
    labor_total = fields.Monetary(string='Labor Total', compute='_compute_line_type_totals', currency_field='currency_id')
    parts_total = fields.Monetary(string='Parts Total', compute='_compute_line_type_totals', currency_field='currency_id')
    service_total = fields.Monetary(string='Service Total', compute='_compute_line_type_totals', currency_field='currency_id')

    def action_print_car_service_invoice(self):
        """Print car service invoice instead of regular invoice"""
        self.ensure_one()

        if not self.service_id:
            # Fallback to regular invoice report if no service
            return self.env.ref('account.account_invoices').report_action(self)
        
        lang = self.partner_id.lang or self.partner_id.commercial_partner_id.lang or self.env.user.lang
        # Return custom car service invoice report
        return self.env.ref('egypos_car_services.action_report_car_service_invoice').with_context(lang=lang).report_action(self)

    def _egypos_get_payment_qr_code_url(self, silent_errors=False):
        """Return a payment QR URL even if display_qr_code is disabled."""
        self.ensure_one()

        # Prefer the built-in generation when enabled.
        if self.display_qr_code:
            return self._generate_qr_code(silent_errors=silent_errors)

        bank = self.partner_bank_id or self.company_id.partner_id.bank_ids[:1]
        if not bank:
            return None

        amount = self.amount_residual or self.amount_total
        if not amount:
            return None

        qr_code_method = self.qr_code_method
        if qr_code_method:
            error_msg = bank._get_error_messages_for_qr(
                qr_code_method, self.partner_id, self.currency_id
            )
            if error_msg:
                return None
        else:
            for candidate_method, _candidate_name in self.env['res.partner.bank'].get_available_qr_methods_in_sequence():
                error_msg = bank._get_error_messages_for_qr(
                    candidate_method, self.partner_id, self.currency_id
                )
                if not error_msg:
                    qr_code_method = candidate_method
                    break

        if not qr_code_method:
            return None

        unstruct_ref = self.payment_reference or self.name
        return bank.build_qr_code_base64(
            amount,
            unstruct_ref,
            self.payment_reference,
            self.currency_id,
            self.partner_id,
            qr_code_method,
            silent_errors=silent_errors,
        )

    @api.depends('line_ids.sale_line_ids.order_id.service_id')
    def _compute_service_id(self):
        """Compute service from sale order lines"""
        for move in self:
            service = False
            vehicle = False

            # Get service from invoice lines -> sale lines -> sale order
            for line in move.line_ids:
                if line.sale_line_ids:
                    for sale_line in line.sale_line_ids:
                        if sale_line.order_id.service_id:
                            service = sale_line.order_id.service_id
                            vehicle = service.vehicle_id
                            break
                if service:
                    break

            move.service_id = service
            move.vehicle_id = vehicle

    @api.depends('invoice_line_ids.service_line_type', 'invoice_line_ids.price_total')
    def _compute_line_type_totals(self):
        """Compute totals by service line type for reports"""
        for move in self:
            labor_total = 0.0
            parts_total = 0.0
            service_total = 0.0

            for line in move.invoice_line_ids:
                if line.service_line_type == 'labor':
                    labor_total += line.price_total
                elif line.service_line_type == 'parts':
                    parts_total += line.price_total
                elif line.service_line_type == 'service':
                    service_total += line.price_total

            move.labor_total = labor_total
            move.parts_total = parts_total
            move.service_total = service_total


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    service_line_type = fields.Selection([
        ('labor', 'External'),
        ('parts', 'Parts'),
        ('service', 'Service'),
    ], string='Service Type', compute='_compute_service_line_type', store=True, help='Type of service line (from car service)')

    @api.depends('sale_line_ids.service_line_type')
    def _compute_service_line_type(self):
        """Get service line type from sale order line"""
        for line in self:
            line_type = False
            if line.sale_line_ids:
                # Get the line type from the first sale line (they should all be the same)
                for sale_line in line.sale_line_ids:
                    if sale_line.service_line_type:
                        line_type = sale_line.service_line_type
                        break
            line.service_line_type = line_type
