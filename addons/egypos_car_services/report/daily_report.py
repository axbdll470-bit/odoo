from odoo import models, api, fields
from datetime import datetime

class DailyReport(models.AbstractModel):
    _name = 'report.egypos_car_services.report_daily'
    _description = 'Daily Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        date_selected = data.get('date')
        company_id = data.get('company_id')
        company = self.env['res.company'].browse(company_id)
        
        if isinstance(date_selected, str):
            date_obj = fields.Date.from_string(date_selected)
        else:
            date_obj = date_selected
            
        # Prepare datetime range for datetime fields
        start_datetime = datetime.combine(date_obj, datetime.min.time())
        end_datetime = datetime.combine(date_obj, datetime.max.time())
        
        # 1. Daily Sales (Confirmed Sale Orders)
        # date_order is datetime
        sales = self.env['sale.order'].search([
            ('date_order', '>=', start_datetime),
            ('date_order', '<=', end_datetime),
            ('state', 'in', ['sale', 'done']),
            ('company_id', '=', company_id)
        ])
        
        # 2. Daily Invoiced (Posted Invoices)
        # invoice_date is date
        invoices = self.env['account.move'].search([
            ('invoice_date', '=', date_obj),
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('company_id', '=', company_id)
        ])
        
        # 3. Daily Payments
        # Fetch ALL payments for the date to ensure we don't miss any due to filters
        all_payments = self.env['account.payment'].search([
            ('date', '=', date_obj),
            ('company_id', '=', company_id)
        ])
        
        # Split into Inbound and Outbound
        # We include Draft payments but maybe mark them? 
        # For the totals, we should probably only sum Posted, but for the list we can show all.
        # Let's show all and let the user see the status.
        
        inbound_payments = all_payments.filtered(lambda p: p.payment_type == 'inbound')
        outbound_payments = all_payments.filtered(lambda p: p.payment_type == 'outbound')
        
        # 4. Daily Payment Methods (Group by Journal) - For Inbound Payments (Draft + Posted)
        inbound_payment_methods = {}
        for payment in inbound_payments.filtered(lambda p: p.state != 'cancel'):
            journal_name = payment.journal_id.name
            amount = payment.amount
            if journal_name in inbound_payment_methods:
                inbound_payment_methods[journal_name] += amount
            else:
                inbound_payment_methods[journal_name] = amount

        # 4b. Daily Payment Methods (Group by Journal) - For Outbound Payments (Draft + Posted)
        outbound_payment_methods = {}
        for payment in outbound_payments.filtered(lambda p: p.state != 'cancel'):
            journal_name = payment.journal_id.name
            amount = payment.amount
            if journal_name in outbound_payment_methods:
                outbound_payment_methods[journal_name] += amount
            else:
                outbound_payment_methods[journal_name] = amount
                
        # 5. Daily Return Invoices (Credit Notes)
        # invoice_date is date
        returns = self.env['account.move'].search([
            ('invoice_date', '=', date_obj),
            ('move_type', '=', 'out_refund'),
            ('state', '=', 'posted'),
            ('company_id', '=', company_id)
        ])
        
        # 6. Daily Stock Movements (Done Stock Moves)
        # date is datetime
        stock_moves = self.env['stock.move'].search([
            ('date', '>=', start_datetime),
            ('date', '<=', end_datetime),
            ('state', '=', 'done'),
            ('company_id', '=', company_id)
        ])
        
        # 7. Daily Services (Car Services)
        # service_date is date
        services = self.env['car.service'].search([
            ('service_date', '=', date_obj),
            ('company_id', '=', company_id)
        ])

        # 8. Daily Purchase Orders
        purchase_orders = self.env['purchase.order'].search([
            ('date_order', '>=', start_datetime),
            ('date_order', '<=', end_datetime),
            ('state', 'in', ['purchase', 'done']),
            ('company_id', '=', company_id)
        ])

        # 9. Daily Bills
        bills = self.env['account.move'].search([
            ('invoice_date', '=', date_obj),
            ('move_type', '=', 'in_invoice'),
            ('state', '=', 'posted'),
            ('company_id', '=', company_id)
        ])

        return {
            'doc_ids': docids,
            'doc_model': 'daily.report.wizard',
            'data': data,
            'date': date_obj,
            'company': company,
            'sales': sales,
            'invoices': invoices,
            'inbound_payments': inbound_payments,
            'outbound_payments': outbound_payments,
            'inbound_payment_methods': inbound_payment_methods,
            'outbound_payment_methods': outbound_payment_methods,
            'returns': returns,
            'stock_moves': stock_moves,
            'services': services,
            'purchase_orders': purchase_orders,
            'bills': bills,
        }
