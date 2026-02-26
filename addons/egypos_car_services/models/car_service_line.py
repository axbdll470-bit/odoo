# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from datetime import timedelta
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class CarServiceLine(models.Model):
    _name = 'car.service.line'
    _description = 'Car Service Line'
    _order = 'sequence, id'

    # Basic fields
    service_id = fields.Many2one('car.service', string='Service', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(string='Sequence', default=10)

    # Product information
    product_id = fields.Many2one('product.product', string='Product/Service', required=True, domain=[('sale_ok', '=', True)])
    name = fields.Text(string='Description', required=True)
    line_type = fields.Selection([
        ('labor', 'External'),
        ('parts', 'Parts'),
        ('service', 'Service'),
    ], string='Type', required=True, default=lambda self: self._default_line_type())

    # Pricing
    quantity = fields.Float(string='Quantity', required=True, default=1.0, digits='Product Unit of Measure')
    price_unit = fields.Float(string='Unit Price', required=True, digits='Product Price')
    tax_ids = fields.Many2many('account.tax', string='Taxes')
    discount = fields.Float(string='Discount (%)', digits='Discount', default=0.0)

    # Computed fields
    price_subtotal = fields.Monetary(string='Subtotal', compute='_compute_amount', store=True, currency_field='currency_id')
    price_total = fields.Monetary(string='Total', compute='_compute_amount', store=True, currency_field='currency_id')

    # Currency
    currency_id = fields.Many2one('res.currency', string='Currency', related='service_id.currency_id', store=True)
    company_id = fields.Many2one('res.company', string='Company', related='service_id.company_id', store=True)

    # Sale order link (for tracking which SO this line was added to)
    sale_order_id = fields.Many2one('sale.order', string='Sale Order', readonly=True, copy=False, help='Sale order this line was added to')
    is_billed = fields.Boolean(string='Billed', compute='_compute_is_billed', store=True, help='Whether this line has been added to a sale order')

    # Stock forecast widget fields
    product_type = fields.Selection(related='product_id.type', readonly=True)
    product_uom = fields.Many2one('uom.uom', string='Unit of Measure', related='product_id.uom_id', readonly=True)
    product_uom_id = fields.Many2one('uom.uom', string='Product UoM', related='product_id.uom_id', readonly=True)  # Alias for widget
    state = fields.Selection(related='service_id.state', string='Service State', store=False, readonly=True)
    customer_lead = fields.Float(
        string='Delivery Lead Time',
        default=0.0,
        help="Number of days between the service date and the delivery date."
    )

    # Warehouse for stock availability
    warehouse_id = fields.Many2one('stock.warehouse', string='Warehouse', compute='_compute_warehouse_id', store=True, readonly=False)

    # Forecast fields for qty_at_date widget
    forecast_expected_date = fields.Datetime(string='Expected Date', compute='_compute_qty_at_date', store=False)
    free_qty_today = fields.Float(string='Free Qty Today', compute='_compute_qty_at_date', digits='Product Unit of Measure', store=False)
    qty_available_today = fields.Float(string='Available Qty Today', compute='_compute_qty_at_date', store=False)
    virtual_available_at_date = fields.Float(string='Forecast Qty', compute='_compute_qty_at_date', digits='Product Unit of Measure', store=False)
    scheduled_date = fields.Datetime(string='Scheduled Date', compute='_compute_qty_at_date', store=False)
    qty_to_deliver = fields.Float(string='Qty to Deliver', compute='_compute_qty_to_deliver', digits='Product Unit of Measure', store=False)
    display_qty_widget = fields.Boolean(string='Display Forecast Widget', compute='_compute_qty_to_deliver', store=False)
    is_mto = fields.Boolean(string='Is MTO', compute='_compute_is_mto', store=False)

    # Stock moves - for widget compatibility (will be populated when sale order is created)
    move_ids = fields.One2many('stock.move', 'car_service_line_id', string='Stock Moves', readonly=True, copy=False)

    @api.depends('service_id.partner_id', 'company_id')
    def _compute_warehouse_id(self):
        """Get the warehouse from company or partner"""
        for line in self:
            if line.service_id.partner_id:
                # Try to get warehouse from partner's preferred warehouse or use company's main warehouse
                warehouse = self.env['stock.warehouse'].search([
                    ('company_id', '=', line.company_id.id or self.env.company.id)
                ], limit=1)
                line.warehouse_id = warehouse
            else:
                line.warehouse_id = False

    @api.depends('product_id', 'product_type', 'quantity', 'is_billed')
    def _compute_qty_to_deliver(self):
        """Determine if forecast widget should be displayed"""
        for line in self:
            # Only show widget for storable/consumable products (goods) that haven't been billed yet
            if (line.product_type == 'consu' and
                not line.is_billed and
                line.quantity > 0):
                line.display_qty_widget = True
                line.qty_to_deliver = line.quantity
            else:
                line.display_qty_widget = False
                line.qty_to_deliver = 0.0

    @api.depends('product_id', 'product_id.route_ids')
    def _compute_is_mto(self):
        """Check if product uses Make to Order route"""
        for line in self:
            line.is_mto = False
            if line.product_id and line.product_type == 'consu':
                # Check if product has MTO route
                mto_route = self.env.ref('stock.route_warehouse0_mto', raise_if_not_found=False)
                if mto_route:
                    line.is_mto = mto_route in (line.product_id.route_ids | line.product_id.categ_id.route_ids)

    @api.depends('product_id', 'customer_lead', 'quantity', 'product_uom', 'service_id.service_date', 'warehouse_id')
    def _compute_qty_at_date(self):
        """Compute stock quantities at scheduled delivery date"""
        # Set default values
        for line in self:
            line.scheduled_date = False
            line.forecast_expected_date = False
            line.free_qty_today = 0.0
            line.qty_available_today = 0.0
            line.virtual_available_at_date = 0.0

        # Filter lines that need quantity computation
        lines_to_compute = self.filtered(
            lambda l: l.product_type == 'consu'
            and l.product_id
            and not l.is_billed
            and l.warehouse_id
        )

        if not lines_to_compute:
            return

        # Compute scheduled date from service date + customer lead
        for line in lines_to_compute:
            service_date = line.service_id.service_date or fields.Date.today()
            # Convert date to datetime and add lead time
            scheduled_datetime = fields.Datetime.to_datetime(service_date)
            if line.customer_lead:
                scheduled_datetime += timedelta(days=line.customer_lead)
            line.scheduled_date = scheduled_datetime

        # Group lines by warehouse and scheduled date for batch processing
        grouped_lines = {}
        for line in lines_to_compute:
            key = (line.warehouse_id.id, line.scheduled_date)
            if key not in grouped_lines:
                grouped_lines[key] = self.env['car.service.line']
            grouped_lines[key] |= line

        # Compute quantities for each group
        for (warehouse_id, scheduled_date), lines in grouped_lines.items():
            for line in lines:
                # Get stock quantities with warehouse context
                product_with_warehouse = line.product_id.with_context(warehouse=warehouse_id)

                # Get current stock levels (today)
                line.qty_available_today = product_with_warehouse.qty_available  # On hand qty
                line.free_qty_today = product_with_warehouse.free_qty  # Available qty (on hand - reserved)

                # Get forecasted quantity at scheduled date
                # For draft services, virtual_available should reflect what will be available
                # Since we haven't created moves yet, use virtual_available (which includes planned moves)
                product_at_date = line.product_id.with_context(
                    warehouse=warehouse_id,
                    to_date=scheduled_date
                )

                # Get virtual_available which includes: on_hand + incoming - outgoing
                virtual_at_date = product_at_date.virtual_available

                # If virtual_available at date is 0 or not set, use free_qty_today as fallback
                # This handles cases where to_date context doesn't work as expected
                if virtual_at_date == 0 and line.free_qty_today > 0:
                    line.virtual_available_at_date = line.free_qty_today
                else:
                    line.virtual_available_at_date = virtual_at_date

                # For MTO products, expected date is scheduled date + product lead time
                if line.is_mto and line.product_id.seller_ids:
                    seller_delay = line.product_id.seller_ids[0].delay if line.product_id.seller_ids else 0
                    line.forecast_expected_date = scheduled_date + timedelta(days=seller_delay)
                else:
                    # For regular products, check if we have enough stock
                    if line.virtual_available_at_date >= line.quantity:
                        line.forecast_expected_date = scheduled_date
                    else:
                        # If not enough stock, forecast when we'll have it (simplified)
                        line.forecast_expected_date = scheduled_date + timedelta(days=7)  # Default 7 days

    @api.depends('sale_order_id')
    def _compute_is_billed(self):
        """Compute if the line has been added to a sale order"""
        for line in self:
            line.is_billed = bool(line.sale_order_id)

    @api.depends('quantity', 'price_unit', 'tax_ids', 'discount')
    def _compute_amount(self):
        """Compute the amounts of the service line"""
        for line in self:
            price = line.price_unit * (1 - (line.discount or 0.0) / 100.0)
            taxes = line.tax_ids.compute_all(
                price,
                line.currency_id,
                line.quantity,
                product=line.product_id,
                partner=line.service_id.partner_id
            )
            line.price_subtotal = taxes['total_excluded']
            line.price_total = taxes['total_included']

    @api.onchange('product_id')
    def _onchange_product_id(self):
        """Auto-fill product information when product is selected"""
        if not self.product_id:
            return

        product = self.product_id

        # Set product name as description
        self.name = product.display_name

        # Set unit price from product
        self.price_unit = product.list_price

        # Set taxes from product
        if product.taxes_id:
            self.tax_ids = product.taxes_id

        # Keep the type selected by the create action (Add Labor/Add Parts/Add Service).
        forced_line_type = self._default_line_type()
        if forced_line_type and forced_line_type != 'service':
            self.line_type = forced_line_type
            return

        # Auto-set line type based on product category (if you have such logic)
        # This is optional and can be customized based on your needs
        if product.categ_id:
            categ_name = product.categ_id.name.lower()
            if 'labor' in categ_name or 'labour' in categ_name:
                self.line_type = 'labor'
            elif 'part' in categ_name or 'spare' in categ_name:
                self.line_type = 'parts'
            else:
                self.line_type = 'service'

    @api.constrains('quantity', 'price_unit')
    def _check_amounts(self):
        """Validate quantity and price"""
        for line in self:
            if line.quantity <= 0:
                raise ValidationError(_('Quantity must be greater than zero.'))
            if line.price_unit < 0:
                raise ValidationError(_('Unit price cannot be negative.'))

    @api.constrains('discount')
    def _check_discount(self):
        """Validate discount percentage"""
        for line in self:
            if line.discount < 0 or line.discount > 100:
                raise ValidationError(_('Discount must be between 0 and 100.'))

    def write(self, vals):
        """Prevent editing billed lines"""
        # Check if any line is already billed
        billed_lines = self.filtered('is_billed')
        if billed_lines:
            # Allow updating sale_order_id (for internal linking), but nothing else
            if set(vals.keys()) - {'sale_order_id'}:
                raise UserError(_('Cannot modify service lines that have been added to a sale order. Please create a new line instead.'))

        return super().write(vals)

    def unlink(self):
        """Prevent deleting billed lines"""
        billed_lines = self.filtered('is_billed')
        if billed_lines:
            raise UserError(_('Cannot delete service lines that have been added to a sale order.'))

        return super().unlink()

    def _compute_display_name(self):
        """Display line type and product name"""
        for line in self:
            line.display_name = f"[{dict(line._fields['line_type'].selection).get(line.line_type)}] {line.product_id.name}"

    @api.model
    def _default_line_type(self):
        """Resolve line type from context when creating from custom add buttons."""
        selection_values = dict(self._fields['line_type'].selection)
        ctx_line_type = (
            self.env.context.get('default_line_type')
            or self.env.context.get('line_type')
            or self.env.context.get('default_service_line_type')
            or self.env.context.get('service_line_type')
        )
        return ctx_line_type if ctx_line_type in selection_values else 'service'

    @api.model
    def default_get(self, fields_list):
        defaults = super().default_get(fields_list)
        if 'line_type' in fields_list:
            defaults['line_type'] = self._default_line_type()
        return defaults
