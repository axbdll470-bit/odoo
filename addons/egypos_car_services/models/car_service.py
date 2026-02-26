# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class CarService(models.Model):
    _name = 'car.service'
    _description = 'Car Service Record'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'service_date desc, id desc'

    @api.model
    def default_get(self, fields_list):
        """Ensure checklist template starts empty unless explicitly provided"""
        defaults = super().default_get(fields_list)
        if 'checklist_template_id' in fields_list and 'default_checklist_template_id' not in self.env.context:
            defaults['checklist_template_id'] = False
        return defaults

    name = fields.Char(string='Service Reference', required=True, copy=False, readonly=True, default='New')
    vehicle_id = fields.Many2one(
        'workshop.vehicle',
        string='Vehicle',
        required=True,
        tracking=True,
        ondelete='cascade',
        domain="[('state', '=', 'active'), ('owner_id', '=', partner_id)]",
    )
    partner_id = fields.Many2one('res.partner', string='Car Owner', tracking=True, store=True)
    service_date = fields.Date(string='Service Date', default=fields.Date.today, required=True, tracking=True)

    # Vehicle info (for quick reference)
    license_plate = fields.Char(string='License Plate', related='vehicle_id.plate_number', store=True, readonly=True)
    vehicle_brand_id = fields.Many2one(
        'workshop.vehicle.brand',
        string='Vehicle Brand',
        related='vehicle_id.brand_id',
        store=True,
        readonly=True,
    )
    vehicle_model = fields.Char(string='Vehicle Model', related='vehicle_id.model_id.name', readonly=True)

    # Partner info (for quick reference)
    partner_phone = fields.Char(string='Car Owner Phone', related='partner_id.phone', readonly=True)

    # Service details
    description = fields.Text(string='Service Description')
    visit_reason = fields.Char(
        string='Visit Reason',
        help='Short description of the problem reported by the customer.',
        tracking=True,
        required=True,
    )
    diagnosed_issue = fields.Char(
        string='Diagnosed Issue',
        help='Actual root cause identified after inspection.',
        tracking=True,
    )
    technician_id = fields.Many2one(
        'hr.employee',
        string='Technician',
        tracking=True,
        required=True,
        help='Assign the employee responsible for this service.',
    )

    # Odometer
    odometer_reading = fields.Float(string='Odometer Reading (km)', required=True, tracking=True)

    # Checklist
    checklist_ids = fields.One2many('service.checklist', 'service_id', string='Service Checklist')
    checklist_template_id = fields.Many2one('service.checklist.template', string='Checklist Template')

    # Maintenance Rule (auto-populate service lines)
    maintenance_rule_id = fields.Many2one('car.maintenance.rule', string='Maintenance Rule', help='Select a maintenance rule to auto-add products to service lines')

    # Notes
    technician_notes = fields.Text(string='Technician Notes', help='Internal notes for technicians')
    customer_notes = fields.Text(string='Customer Notes', help='Notes visible to customer')

    # Service Lines (new approach - add products first, then create SO)
    service_line_ids = fields.One2many('car.service.line', 'service_id', string='Service Lines')

    # Sale Order integration (support multiple sale orders)
    sale_order_ids = fields.One2many('sale.order', 'service_id', string='Sale Orders', readonly=True, copy=False)
    sale_order_count = fields.Integer(string='Sale Order Count', compute='_compute_sale_order_count')

    # Invoice integration (computed from sale orders)
    invoice_ids = fields.Many2many('account.move', string='Invoices', compute='_compute_invoices', readonly=True, copy=False)
    invoice_count = fields.Integer(string='Invoice Count', compute='_compute_invoices')
    # can_create_invoice = fields.Boolean(string='Can Create Invoice', compute='_compute_can_create_invoice')  # Moved to sale order

    # Delivery integration (computed from sale orders)
    picking_ids = fields.Many2many('stock.picking', string='Deliveries', compute='_compute_pickings', readonly=True, copy=False)
    picking_count = fields.Integer(string='Delivery Count', compute='_compute_pickings')

    # Cost computed from service lines (not from SO)
    total_cost = fields.Monetary(string='Total Cost', compute='_compute_total_cost', store=True, currency_field='currency_id')
    unbilled_amount = fields.Monetary(string='Unbilled Amount', compute='_compute_unbilled_amount', currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    # Cost breakdown by line type (for reports)
    labor_total = fields.Monetary(string='Labor Total', compute='_compute_cost_breakdown', store=True, currency_field='currency_id')
    parts_total = fields.Monetary(string='Parts Total', compute='_compute_cost_breakdown', store=True, currency_field='currency_id')
    service_total = fields.Monetary(string='Service Total', compute='_compute_cost_breakdown', store=True, currency_field='currency_id')

    # Priority
    priority = fields.Selection([
        ('0', 'None'),
        ('1', 'Low'),
        ('2', 'Medium'),
        ('3', 'High'),
    ], string='Priority', default='0', tracking=True, help='Service priority level')

    # State
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancel', 'Cancelled'),
    ], string='Status', default='draft', required=True, tracking=True, group_expand='_read_group_state')

    # Computed fields
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('sale_order_ids')
    def _compute_sale_order_count(self):
        """Count number of sale orders"""
        for service in self:
            service.sale_order_count = len(service.sale_order_ids)

    @api.depends('sale_order_ids.invoice_ids')
    def _compute_invoices(self):
        """Compute invoices from all sale orders"""
        for service in self:
            # Get all invoices from all sale orders
            invoices = service.sale_order_ids.mapped('invoice_ids').filtered(
                lambda inv: inv.move_type in ['out_invoice', 'out_refund']
            )
            service.invoice_ids = invoices
            service.invoice_count = len(invoices)

    # @api.depends('sale_order_ids.invoice_status', 'sale_order_ids.state')
    # def _compute_can_create_invoice(self):
    #     """Check if any sale orders have items ready to invoice - Moved to sale order"""
    #     for service in self:
    #         # Check if any confirmed sale orders have items to invoice
    #         can_invoice = any(
    #             so.state == 'sale' and so.invoice_status in ['to invoice', 'upselling']
    #             for so in service.sale_order_ids
    #         )
    #         service.can_create_invoice = can_invoice

    @api.depends('sale_order_ids.picking_ids')
    def _compute_pickings(self):
        """Compute deliveries from all sale orders"""
        for service in self:
            # Get all pickings (deliveries) from all sale orders
            pickings = service.sale_order_ids.mapped('picking_ids')
            service.picking_ids = pickings
            service.picking_count = len(pickings)

    @api.depends('service_line_ids.price_total')
    def _compute_total_cost(self):
        """Compute total cost from service lines"""
        for service in self:
            service.total_cost = sum(service.service_line_ids.mapped('price_total'))

    @api.depends('service_line_ids.price_total', 'service_line_ids.is_billed')
    def _compute_unbilled_amount(self):
        """Compute amount not yet added to sale orders"""
        for service in self:
            unbilled_lines = service.service_line_ids.filtered(lambda l: not l.is_billed)
            service.unbilled_amount = sum(unbilled_lines.mapped('price_total'))

    @api.depends('service_line_ids.price_total', 'service_line_ids.line_type')
    def _compute_cost_breakdown(self):
        """Compute costs by line type for reports"""
        for service in self:
            labor_lines = service.service_line_ids.filtered(lambda l: l.line_type == 'labor')
            parts_lines = service.service_line_ids.filtered(lambda l: l.line_type == 'parts')
            service_lines = service.service_line_ids.filtered(lambda l: l.line_type == 'service')

            service.labor_total = sum(labor_lines.mapped('price_total'))
            service.parts_total = sum(parts_lines.mapped('price_total'))
            service.service_total = sum(service_lines.mapped('price_total'))

    @api.model_create_multi
    def create(self, vals_list):
        """Generate sequence number for new services"""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('car.service') or 'New'

            # Auto-set partner_id from vehicle owner if vehicle_id is provided but partner_id is not
            if 'vehicle_id' in vals and vals.get('vehicle_id') and 'partner_id' not in vals:
                vehicle = self.env['workshop.vehicle'].browse(vals['vehicle_id'])
                if vehicle.exists() and vehicle.owner_id:
                    vals['partner_id'] = vehicle.owner_id.id

        services = super().create(vals_list)
        return services

    def write(self, vals):
        """Override write for custom logic"""
        if 'vehicle_id' in vals and 'partner_id' not in vals:
            vehicle = self.env['workshop.vehicle'].browse(vals.get('vehicle_id'))
            if vehicle.exists() and vehicle.owner_id:
                vals = dict(vals)
                vals['partner_id'] = vehicle.owner_id.id
        return super().write(vals)

    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        """Clear vehicle if it does not belong to the selected partner."""
        if not self.partner_id:
            self.vehicle_id = False
            self.odometer_reading = False
            return
        if self.vehicle_id and self.vehicle_id.owner_id != self.partner_id:
            self.vehicle_id = False
            self.odometer_reading = False

    @api.onchange('vehicle_id')
    def _onchange_vehicle_id(self):
        """Auto-fill partner and odometer when vehicle is selected"""
        if self.vehicle_id:
            if self.partner_id and self.vehicle_id.owner_id != self.partner_id:
                self.vehicle_id = False
                self.odometer_reading = False
                return {
                    'warning': {
                        'title': _('Invalid Vehicle'),
                        'message': _('The selected vehicle does not belong to the chosen owner.'),
                    }
                }
            self.partner_id = self.vehicle_id.owner_id
            self.odometer_reading = self.vehicle_id.odometer
        else:
            self.odometer_reading = False

    @api.onchange('checklist_template_id')
    def _onchange_checklist_template(self):
        """Load checklist items from template"""
        if self.checklist_template_id:
            checklist_lines = []
            for template_line in self.checklist_template_id.line_ids:
                checklist_lines.append((0, 0, {
                    'name': template_line.name,
                    'description': template_line.description,
                    'is_checked': False,
                }))
            self.checklist_ids = checklist_lines

    @api.onchange('maintenance_rule_id')
    def _onchange_maintenance_rule(self):
        """Load products and checklist from maintenance rule"""
        if self.maintenance_rule_id:
            # Load checklist template if defined
            if self.maintenance_rule_id.checklist_template_id:
                self.checklist_template_id = self.maintenance_rule_id.checklist_template_id
                # Trigger the checklist template onchange
                self._onchange_checklist_template()

            # Clear all existing service lines and add new ones from maintenance rule
            new_lines = []

            # Add lines from maintenance rule
            for product in self.maintenance_rule_id.product_ids:
                # Determine line type based on product category
                line_type = 'service'
                if product.categ_id:
                    categ_name = product.categ_id.name.lower()
                    if 'labor' in categ_name or 'labour' in categ_name:
                        line_type = 'labor'
                    elif 'part' in categ_name or 'spare' in categ_name:
                        line_type = 'parts'

                new_lines.append((0, 0, {
                    'product_id': product.id,
                    'name': product.display_name,
                    'quantity': 1,
                    'price_unit': product.list_price,
                    'tax_ids': [(6, 0, product.taxes_id.ids)],
                    'line_type': line_type,
                }))

            # Replace all service lines with new ones
            self.service_line_ids = [(5, 0, 0)] + new_lines

    def action_start_service(self):
        """Start the service"""
        self.ensure_one()
        self.write({'state': 'in_progress'})

    def action_complete_service(self):
        """Mark service as complete and update vehicle odometer"""
        self.ensure_one()

        # Validate that service has items
        if not self.service_line_ids:
            raise UserError(_('Cannot complete service without any service items/products.'))

        # Update vehicle odometer
        if self.odometer_reading > self.vehicle_id.odometer:
            self.vehicle_id.odometer = self.odometer_reading

        self.write({'state': 'done'})

    def action_cancel_service(self):
        """Cancel the service"""
        self.ensure_one()

        # Check if any sale orders are confirmed
        confirmed_orders = self.sale_order_ids.filtered(lambda so: so.state not in ['draft', 'sent', 'cancel'])
        if confirmed_orders:
            raise UserError(_('Cannot cancel service with confirmed sale orders. Cancel the sale orders first.'))

        self.write({'state': 'cancel'})

        # Cancel any draft sale orders
        draft_orders = self.sale_order_ids.filtered(lambda so: so.state in ['draft', 'sent'])
        if draft_orders:
            draft_orders.action_cancel()

    def action_reset_to_draft(self):
        """Reset to draft"""
        self.ensure_one()
        self.write({'state': 'draft'})

    def action_create_sale_order(self):
        """Create a new sale order from unbilled service lines"""
        self.ensure_one()

        # Get unbilled lines
        unbilled_lines = self.service_line_ids.filtered(lambda l: not l.is_billed)

        if not unbilled_lines:
            raise UserError(_('No unbilled service lines to add to sale order. All lines have already been billed.'))

        # Create sale order
        sale_order = self.env['sale.order'].create({
            'partner_id': self.partner_id.id,
            'service_id': self.id,
            'origin': self.name,
            'date_order': self.service_date,
            'company_id': self.company_id.id,
            'note': f'Service for vehicle: {self.vehicle_id.name or self.license_plate}',
        })

        # Convert service lines to sale order lines
        for line in unbilled_lines:
            self.env['sale.order.line'].create({
                'order_id': sale_order.id,
                'product_id': line.product_id.id,
                'name': line.name,
                'product_uom_qty': line.quantity,
                'price_unit': line.price_unit,
                'tax_ids': [(6, 0, line.tax_ids.ids)],
                'discount': line.discount,
                'service_line_type': line.line_type,  # Track service line type
            })

            # Mark line as billed
            line.write({'sale_order_id': sale_order.id})

        # Return action to view the new sale order
        return {
            'name': _('Sale Order - %s', self.name),
            'type': 'ir.actions.act_window',
            'res_model': 'sale.order',
            'res_id': sale_order.id,
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'current',
        }

    def action_view_sale_orders(self):
        """View all sale orders linked to this service"""
        self.ensure_one()

        action = self.env['ir.actions.act_window']._for_xml_id('sale.action_orders')

        if len(self.sale_order_ids) == 1:
            # Single sale order - open form view
            action.update({
                'views': [(False, 'form')],
                'res_id': self.sale_order_ids.id,
            })
        else:
            # Multiple sale orders - open list view
            action.update({
                'domain': [('id', 'in', self.sale_order_ids.ids)],
                'context': {'default_service_id': self.id},
            })

        return action

    def action_view_invoices(self):
        """View all invoices linked to this service"""
        self.ensure_one()

        action = self.env['ir.actions.act_window']._for_xml_id('account.action_move_out_invoice_type')

        if len(self.invoice_ids) == 1:
            # Single invoice - open form view
            action.update({
                'views': [(False, 'form')],
                'res_id': self.invoice_ids.id,
            })
        else:
            # Multiple invoices - open list view
            action.update({
                'domain': [('id', 'in', self.invoice_ids.ids)],
            })

        return action

    def action_view_deliveries(self):
        """View all deliveries linked to this service"""
        self.ensure_one()

        action = self.env['ir.actions.act_window']._for_xml_id('stock.action_picking_tree_all')

        if len(self.picking_ids) == 1:
            # Single delivery - open form view
            action.update({
                'views': [(False, 'form')],
                'res_id': self.picking_ids.id,
            })
        else:
            # Multiple deliveries - open list view
            action.update({
                'domain': [('id', 'in', self.picking_ids.ids)],
            })

        return action

    # def action_create_invoice(self):
    #     """Create invoice directly from sale orders without wizard - Moved to sale order"""
    #     # This method has been moved to sale_order.action_create_invoice_from_service
    #     # to provide better user experience and cleaner workflow

    @api.constrains('odometer_reading')
    def _check_odometer_reading(self):
        """Validate odometer reading"""
        for service in self:
            if service.odometer_reading <= 0:
                raise ValidationError(_('Odometer reading must be greater than 0.'))

    @api.constrains('partner_id', 'vehicle_id')
    def _check_partner_vehicle_owner(self):
        """Ensure the vehicle belongs to the selected partner."""
        for service in self:
            if service.vehicle_id and service.partner_id and service.vehicle_id.owner_id != service.partner_id:
                raise ValidationError(_('The selected vehicle does not belong to the chosen owner.'))

    def _read_group_state(self, states, domain):
        """Ensure state columns appear in the correct order in kanban view"""
        # Return states in the same order as defined in the field
        state_order = ['draft', 'in_progress', 'done', 'cancel']
        return state_order
