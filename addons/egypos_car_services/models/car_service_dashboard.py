# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta


class CarServiceDashboard(models.Model):
    _name = 'car.service.dashboard'
    _description = 'Car Service Dashboard'

    name = fields.Char(string='Dashboard', default='Car Services Dashboard')

    @api.model
    def get_dashboard_data(self, date_from=None, date_to=None):
        """
        Get comprehensive dashboard data for car services
        Returns data for KPIs, charts, and statistics
        """
        # Default date range: current month
        if not date_from:
            date_from = fields.Date.today().replace(day=1)
        if not date_to:
            date_to = fields.Date.today()

        # Convert to datetime for queries
        if isinstance(date_from, str):
            date_from = fields.Date.from_string(date_from)
        if isinstance(date_to, str):
            date_to = fields.Date.from_string(date_to)

        # Get previous period for comparison
        days_diff = (date_to - date_from).days + 1
        prev_date_from = date_from - timedelta(days=days_diff)
        prev_date_to = date_from - timedelta(days=1)

        return {
            'kpis': self._get_kpis(date_from, date_to, prev_date_from, prev_date_to),
            'service_by_state': self._get_services_by_state(date_from, date_to),
            'revenue_by_month': self._get_revenue_by_month(date_from, date_to),
            'top_products': self._get_top_products(date_from, date_to, limit=10),
            'top_customers': self._get_top_customers(date_from, date_to, limit=10),
            'service_type_breakdown': self._get_service_type_breakdown(date_from, date_to),
            'technician_performance': self._get_technician_performance(date_from, date_to),
            'recent_services': self._get_recent_services(limit=5),
            'vehicle_brand_stats': self._get_vehicle_brand_stats(date_from, date_to),
        }

    def _get_kpis(self, date_from, date_to, prev_date_from, prev_date_to):
        """Calculate key performance indicators"""
        # Current period
        services = self.env['car.service'].search([
            ('service_date', '>=', date_from),
            ('service_date', '<=', date_to),
            ('state', '!=', 'cancel'),
        ])

        # Previous period
        prev_services = self.env['car.service'].search([
            ('service_date', '>=', prev_date_from),
            ('service_date', '<=', prev_date_to),
            ('state', '!=', 'cancel'),
        ])

        # Total services
        total_services = len(services)
        prev_total_services = len(prev_services)
        services_growth = self._calculate_growth(total_services, prev_total_services)

        # Revenue from invoices
        invoices = self.env['account.move'].search([
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('service_id', '!=', False),
        ])
        total_revenue = sum(invoices.mapped('amount_total'))

        prev_invoices = self.env['account.move'].search([
            ('invoice_date', '>=', prev_date_from),
            ('invoice_date', '<=', prev_date_to),
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('service_id', '!=', False),
        ])
        prev_total_revenue = sum(prev_invoices.mapped('amount_total'))
        revenue_growth = self._calculate_growth(total_revenue, prev_total_revenue)

        # Average service value
        avg_service_value = total_revenue / total_services if total_services > 0 else 0
        prev_avg_service_value = prev_total_revenue / prev_total_services if prev_total_services > 0 else 0
        avg_value_growth = self._calculate_growth(avg_service_value, prev_avg_service_value)

        # Completed services
        completed_services = len(services.filtered(lambda s: s.state == 'done'))
        prev_completed = len(prev_services.filtered(lambda s: s.state == 'done'))
        completed_growth = self._calculate_growth(completed_services, prev_completed)

        # In-progress services
        in_progress = len(services.filtered(lambda s: s.state == 'in_progress'))

        # Unique customers
        unique_customers = len(services.mapped('partner_id'))
        prev_unique_customers = len(prev_services.mapped('partner_id'))
        customer_growth = self._calculate_growth(unique_customers, prev_unique_customers)

        # Labor vs Parts vs Service revenue
        labor_revenue = sum(invoices.mapped('labor_total'))
        parts_revenue = sum(invoices.mapped('parts_total'))
        service_revenue = sum(invoices.mapped('service_total'))

        return {
            'total_services': {
                'value': total_services,
                'growth': services_growth,
            },
            'total_revenue': {
                'value': total_revenue,
                'growth': revenue_growth,
                'currency_id': self.env.company.currency_id.id,
            },
            'avg_service_value': {
                'value': avg_service_value,
                'growth': avg_value_growth,
                'currency_id': self.env.company.currency_id.id,
            },
            'completed_services': {
                'value': completed_services,
                'growth': completed_growth,
            },
            'in_progress_services': {
                'value': in_progress,
            },
            'unique_customers': {
                'value': unique_customers,
                'growth': customer_growth,
            },
            'revenue_breakdown': {
                'labor': labor_revenue,
                'parts': parts_revenue,
                'service': service_revenue,
                'currency_id': self.env.company.currency_id.id,
            }
        }

    def _get_services_by_state(self, date_from, date_to):
        """Get service count by state"""
        services = self.env['car.service'].search([
            ('service_date', '>=', date_from),
            ('service_date', '<=', date_to),
        ])

        result = []
        for state in ['draft', 'in_progress', 'done', 'cancel']:
            count = len(services.filtered(lambda s: s.state == state))
            state_name = dict(self.env['car.service']._fields['state'].selection).get(state, state)
            result.append({
                'state': state,
                'name': state_name,
                'count': count,
            })

        return result

    def _get_revenue_by_month(self, date_from, date_to):
        """Get revenue grouped by month for the last 12 months"""
        result = []
        
        # Get last 12 months
        end_date = date_to
        for i in range(11, -1, -1):
            month_start = (end_date - relativedelta(months=i)).replace(day=1)
            if i == 0:
                month_end = end_date
            else:
                month_end = (month_start + relativedelta(months=1)) - timedelta(days=1)

            # Get invoices for this month
            invoices = self.env['account.move'].search([
                ('invoice_date', '>=', month_start),
                ('invoice_date', '<=', month_end),
                ('move_type', '=', 'out_invoice'),
                ('state', '=', 'posted'),
                ('service_id', '!=', False),
            ])

            revenue = sum(invoices.mapped('amount_total'))
            service_count = len(self.env['car.service'].search([
                ('service_date', '>=', month_start),
                ('service_date', '<=', month_end),
                ('state', '!=', 'cancel'),
            ]))

            result.append({
                'month': month_start.strftime('%b %Y'),
                'revenue': revenue,
                'service_count': service_count,
            })

        return result

    def _get_top_products(self, date_from, date_to, limit=10):
        """Get top selling products/services"""
        # Get raw data without product names first
        query = """
            SELECT
                p.id as product_id,
                SUM(sol.product_uom_qty) as quantity,
                SUM(sol.price_subtotal) as revenue,
                sol.service_line_type
            FROM sale_order_line sol
            JOIN sale_order so ON sol.order_id = so.id
            JOIN car_service cs ON so.service_id = cs.id
            JOIN product_product p ON sol.product_id = p.id
            WHERE cs.service_date >= %s
            AND cs.service_date <= %s
            AND so.state IN ('sale', 'done')
            AND cs.state != 'cancel'
            GROUP BY p.id, sol.service_line_type
            ORDER BY revenue DESC
            LIMIT %s
        """

        self.env.cr.execute(query, (date_from, date_to, limit))
        results = self.env.cr.dictfetchall()

        # Get product names using ORM to handle translations properly
        product_ids = [r['product_id'] for r in results]
        products = self.env['product.product'].browse(product_ids)
        product_names = {p.id: p.display_name for p in products}

        # Add names to results
        for result in results:
            result['id'] = result['product_id']
            result['name'] = product_names.get(result['product_id'], 'Unknown Product')
            del result['product_id']

        return results

    def _get_top_customers(self, date_from, date_to, limit=10):
        """Get top customers by revenue"""
        query = """
            SELECT 
                p.id,
                p.name,
                COUNT(DISTINCT cs.id) as service_count,
                COALESCE(SUM(am.amount_total), 0) as total_revenue
            FROM res_partner p
            JOIN car_service cs ON p.id = cs.partner_id
            LEFT JOIN sale_order so ON cs.id = so.service_id
            LEFT JOIN account_move am ON am.service_id = cs.id 
                AND am.state = 'posted' 
                AND am.move_type = 'out_invoice'
            WHERE cs.service_date >= %s
            AND cs.service_date <= %s
            AND cs.state != 'cancel'
            GROUP BY p.id, p.name
            ORDER BY total_revenue DESC
            LIMIT %s
        """
        
        self.env.cr.execute(query, (date_from, date_to, limit))
        results = self.env.cr.dictfetchall()
        
        return results

    def _get_service_type_breakdown(self, date_from, date_to):
        """Get breakdown of revenue by service line type (labor, parts, service)"""
        invoices = self.env['account.move'].search([
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('service_id', '!=', False),
        ])

        labor_total = sum(invoices.mapped('labor_total'))
        parts_total = sum(invoices.mapped('parts_total'))
        service_total = sum(invoices.mapped('service_total'))

        total = labor_total + parts_total + service_total

        return [
            {
                'type': 'labor',
                'name': _('Labor'),
                'amount': labor_total,
                'percentage': (labor_total / total * 100) if total > 0 else 0,
            },
            {
                'type': 'parts',
                'name': _('Parts'),
                'amount': parts_total,
                'percentage': (parts_total / total * 100) if total > 0 else 0,
            },
            {
                'type': 'service',
                'name': _('Service'),
                'amount': service_total,
                'percentage': (service_total / total * 100) if total > 0 else 0,
            },
        ]

    def _get_technician_performance(self, date_from, date_to):
        """Get performance metrics by technician"""
        query = """
            SELECT 
                e.id,
                e.name,
                COUNT(cs.id) as service_count,
                SUM(cs.total_cost) as total_revenue,
                AVG(cs.total_cost) as avg_service_value
            FROM hr_employee e
            JOIN car_service cs ON e.id = cs.technician_id
            WHERE cs.service_date >= %s
            AND cs.service_date <= %s
            AND cs.state != 'cancel'
            GROUP BY e.id, e.name
            ORDER BY total_revenue DESC
        """
        
        self.env.cr.execute(query, (date_from, date_to))
        results = self.env.cr.dictfetchall()
        
        return results

    def _get_recent_services(self, limit=5):
        """Get most recent services"""
        services = self.env['car.service'].search([
            ('state', '!=', 'cancel'),
        ], limit=limit, order='service_date desc, id desc')

        result = []
        for service in services:
            result.append({
                'id': service.id,
                'name': service.name,
                'service_date': service.service_date,
                'partner_name': service.partner_id.name,
                'vehicle': service.vehicle_id.name or service.license_plate,
                'state': service.state,
                'total_cost': service.total_cost,
                'currency_id': service.currency_id.id,
            })

        return result

    def _get_vehicle_brand_stats(self, date_from, date_to):
        """Get statistics by vehicle brand"""
        query = """
            SELECT 
                vb.id,
                vb.name,
                COUNT(cs.id) as service_count,
                SUM(cs.total_cost) as total_revenue
            FROM workshop_vehicle_brand vb
            JOIN workshop_vehicle v ON vb.id = v.brand_id
            JOIN car_service cs ON v.id = cs.vehicle_id
            WHERE cs.service_date >= %s
            AND cs.service_date <= %s
            AND cs.state != 'cancel'
            GROUP BY vb.id, vb.name
            ORDER BY service_count DESC
        """
        
        self.env.cr.execute(query, (date_from, date_to))
        results = self.env.cr.dictfetchall()
        
        return results

    def _calculate_growth(self, current, previous):
        """Calculate growth percentage"""
        if previous == 0:
            return 100.0 if current > 0 else 0.0
        return ((current - previous) / previous) * 100
