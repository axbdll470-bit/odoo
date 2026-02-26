# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    loyalty_points_earned = fields.Float(string='النقاط المكتسبة', readonly=True)
    loyalty_transaction_id = fields.Many2one('loyalty.point.transaction', string='حركة النقاط', readonly=True)

    # عرض الرصيد واستخدام النقاط على الأمر
    loyalty_program_id = fields.Many2one(
        'loyalty.program',
        string='برنامج الولاء',
        compute='_compute_loyalty_program',
        store=False,
    )
    loyalty_points_balance = fields.Float(
        string='رصيد النقاط (مع العميل)',
        compute='_compute_loyalty_points_balance',
        store=False,
    )
    loyalty_reward_id = fields.Many2one(
        'loyalty.reward',
        string='استخدام مكافأة (خصم)',
        domain="[('reward_type', '=', 'discount_percent'), ('program_id', '=', loyalty_program_id), ('active', '=', True)]",
        help='اختر مكافأة خصم لخصم النقاط من رصيد العميل وتطبيق الخصم على الأمر والفاتورة.',
    )
    loyalty_points_used = fields.Float(
        string='النقاط المستخدمة',
        compute='_compute_loyalty_points_used',
        store=True,
        readonly=False,
    )
    loyalty_redemption_id = fields.Many2one(
        'loyalty.redemption',
        string='عملية الاستبدال',
        readonly=True,
        copy=False,
    )

    @api.depends('company_id')
    def _compute_loyalty_program(self):
        Program = self.env['loyalty.program']
        for order in self:
            order.loyalty_program_id = Program.get_active_program(order.company_id)

    @api.depends('partner_id', 'loyalty_program_id')
    def _compute_loyalty_points_balance(self):
        Transaction = self.env['loyalty.point.transaction']
        for order in self:
            if order.partner_id and order.loyalty_program_id:
                partner = order.partner_id.commercial_partner_id
                order.loyalty_points_balance = Transaction.get_partner_balance(partner.id, order.loyalty_program_id.id)
            else:
                order.loyalty_points_balance = 0.0

    @api.depends('loyalty_reward_id')
    def _compute_loyalty_points_used(self):
        for order in self:
            if order.loyalty_reward_id:
                order.loyalty_points_used = order.loyalty_reward_id.points_required
            else:
                order.loyalty_points_used = 0.0

    def _get_loyalty_discount_product(self):
        """المنتج المستخدم كبند خصم ولاء (الصنف الافتراضي للقالب)."""
        template = self.env.ref('loyalty_program.product_template_loyalty_discount', raise_if_not_found=False)
        return template.product_variant_id if template else None

    def _update_loyalty_discount_line(self):
        """إنشاء أو تحديث بند خصم الولاء حسب المكافأة المختارة."""
        self.ensure_one()
        if not self.loyalty_reward_id or self.loyalty_reward_id.reward_type != 'discount_percent':
            # حذف بند الخصم إن وُجد
            self.order_line.filtered('is_loyalty_discount').unlink()
            return
        product = self._get_loyalty_discount_product()
        if not product:
            return
        # مبلغ الخصم = مجموع البنود (بدون بند الولاء) × نسبة الخصم
        lines_without_loyalty = self.order_line.filtered(lambda l: not l.is_loyalty_discount and l.display_type not in ('line_section', 'line_subsection', 'line_note'))
        amount_untaxed = sum(lines_without_loyalty.mapped('price_subtotal'))
        discount_amount = amount_untaxed * (self.loyalty_reward_id.discount_percent / 100.0)
        if discount_amount <= 0:
            self.order_line.filtered('is_loyalty_discount').unlink()
            return
        loyalty_line = self.order_line.filtered('is_loyalty_discount')
        vals = {
            'name': _('خصم الولاء (%s%%) - %s نقطة') % (self.loyalty_reward_id.discount_percent, int(self.loyalty_points_used)),
            'product_id': product.id,
            'product_uom_qty': 1,
            'product_uom_id': product.uom_id.id,
            'price_unit': -discount_amount,
            'is_loyalty_discount': True,
            'order_id': self.id,
        }
        if loyalty_line:
            loyalty_line.write(vals)
        else:
            self.with_context(skip_loyalty_discount_update=True).env['sale.order.line'].create(vals)

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        for order in orders:
            if order.loyalty_reward_id:
                order._update_loyalty_discount_line()
        return orders

    def write(self, vals):
        res = super().write(vals)
        if self.env.context.get('skip_loyalty_discount_update'):
            return res
        if 'loyalty_reward_id' in vals or 'order_line' in vals:
            for order in self:
                if order.loyalty_reward_id:
                    order.with_context(skip_loyalty_discount_update=True)._update_loyalty_discount_line()
                else:
                    order.with_context(skip_loyalty_discount_update=True).order_line.filtered('is_loyalty_discount').unlink()
        return res

    def _action_confirm(self):
        # قبل التأكيد: إنشاء استبدال النقاط إذا تم اختيار مكافأة خصم
        for order in self:
            if order.loyalty_reward_id and not order.loyalty_redemption_id and order.state in ('draft', 'sent'):
                program = order.loyalty_program_id
                if not program:
                    continue
                balance = self.env['loyalty.point.transaction'].get_partner_balance(
                    order.partner_id.commercial_partner_id.id, program.id
                )
                if balance < order.loyalty_points_used:
                    raise UserError(_('رصيد النقاط غير كافٍ. الرصيد: %s، المطلوب: %s') % (int(balance), int(order.loyalty_points_used)))
                redemption = self.env['loyalty.redemption'].create({
                    'partner_id': order.partner_id.commercial_partner_id.id,
                    'reward_id': order.loyalty_reward_id.id,
                    'points_used': order.loyalty_points_used,
                    'sale_order_id': order.id,
                    'state': 'draft',
                    'note': _('استبدال من أمر البيع: %s') % order.name,
                })
                redemption.action_confirm()
                order.loyalty_redemption_id = redemption.id
        res = super()._action_confirm()
        for order in self:
            if order.loyalty_transaction_id:
                continue
            program = self.env['loyalty.program'].get_active_program(order.company_id)
            if not program or not program.earn_from_sale or not order.partner_id:
                continue
            amount = order.amount_total or 0
            if amount < (program.min_amount_to_earn or 0):
                continue
            points = amount * (program.points_per_currency or 0)
            if points <= 0:
                continue
            multiplier = program._get_points_multiplier_for_partner(order.partner_id.commercial_partner_id.id)
            points = round(points * multiplier, 2)
            promo = program.promotion_ids.filtered(lambda p: p.active and p._is_current())[:1]
            tx = self.env['loyalty.point.transaction'].create({
                'partner_id': order.partner_id.commercial_partner_id.id,
                'program_id': program.id,
                'points': points,
                'type': 'earn_sale',
                'state': 'done',
                'ref_sale_order_id': order.id,
                'promotion_id': promo.id if promo else False,
                'note': 'نقاط من تأكيد أمر البيع: %s' % order.name,
            })
            order.write({'loyalty_points_earned': points, 'loyalty_transaction_id': tx.id})
        return res
