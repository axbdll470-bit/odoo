# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class LoyaltyRedemption(models.Model):
    _name = 'loyalty.redemption'
    _description = 'استبدال نقاط الولاء'
    _order = 'create_date desc, id desc'

    name = fields.Char(string='المرجع', readonly=True, copy=False, default='New')
    partner_id = fields.Many2one('res.partner', string='العميل', required=True, ondelete='cascade')
    reward_id = fields.Many2one('loyalty.reward', string='المكافأة', required=True, ondelete='restrict')
    program_id = fields.Many2one('loyalty.program', related='reward_id.program_id', string='برنامج الولاء', store=True)
    points_used = fields.Float(string='النقاط المستخدمة', required=True)
    state = fields.Selection([
        ('draft', 'مسودة'),
        ('done', 'منفذ'),
        ('cancel', 'ملغي'),
    ], string='الحالة', default='draft', required=True)
    # ربط بخدمة أو أمر بيع عند التطبيق
    car_service_id = fields.Many2one('car.service', string='خدمة السيارات', ondelete='set null')
    sale_order_id = fields.Many2one('sale.order', string='أمر البيع', ondelete='set null')
    note = fields.Char(string='ملاحظة')
    transaction_id = fields.Many2one('loyalty.point.transaction', string='حركة الخصم', readonly=True)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('loyalty.redemption') or 'New'
        return super().create(vals)

    def action_confirm(self):
        for rec in self:
            if rec.state != 'draft':
                continue
            balance = self.env['loyalty.point.transaction'].get_partner_balance(rec.partner_id.id, rec.program_id.id)
            if balance < rec.points_used:
                raise UserError(_('رصيد النقاط غير كافٍ. الرصيد: %s، المطلوب: %s') % (balance, rec.points_used))
            # إنشاء حركة خصم
            tx = self.env['loyalty.point.transaction'].create({
                'partner_id': rec.partner_id.id,
                'program_id': rec.program_id.id,
                'points': -rec.points_used,
                'type': 'redeem',
                'state': 'done',
                'ref_redemption_id': rec.id,
                'note': _('استبدال: %s') % rec.reward_id.name,
            })
            rec.write({'state': 'done', 'transaction_id': tx.id})
        return True

    def action_cancel(self):
        self.filtered(lambda r: r.state == 'draft').write({'state': 'cancel'})
        return True
