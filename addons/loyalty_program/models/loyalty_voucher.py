# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LoyaltyVoucher(models.Model):
    _name = 'loyalty.voucher'
    _description = 'كوبون / بطاقة هدية ولاء'

    name = fields.Char(string='الاسم', required=True)
    code = fields.Char(string='الكود', required=True, index=True, copy=False, help='الكود الذي يدخله العميل لاستبدال النقاط أو الخصم')
    program_id = fields.Many2one('loyalty.program', string='برنامج الولاء', required=True, ondelete='restrict')
    state = fields.Selection([
        ('draft', 'مسودة'),
        ('valid', 'صالح للاستخدام'),
        ('used', 'مُستخدَم'),
        ('expired', 'منتهي'),
    ], string='الحالة', default='draft', required=True)
    voucher_type = fields.Selection([
        ('points', 'نقاط مجانية'),
        ('reward', 'مكافأة محددة'),
    ], string='نوع الكوبون', default='points', required=True)
    points_amount = fields.Float(string='عدد النقاط', default=0, help='يُضاف هذا العدد لرصيد العميل عند الاستخدام')
    reward_id = fields.Many2one('loyalty.reward', string='مكافأة مجانية', ondelete='set null', domain="[('program_id', '=', program_id)]")
    valid_from = fields.Date(string='صالح من')
    valid_until = fields.Date(string='صالح حتى')
    partner_id = fields.Many2one('res.partner', string='العميل المستخدم', readonly=True)
    use_date = fields.Datetime(string='تاريخ الاستخدام', readonly=True)
    note = fields.Text(string='ملاحظات')

    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'كود الكوبون يجب أن يكون فريداً.'),
    ]

    @api.constrains('points_amount', 'voucher_type', 'reward_id')
    def _check_value(self):
        for v in self:
            if v.voucher_type == 'points' and v.points_amount <= 0:
                raise ValidationError(_('يجب تحديد عدد النقاط أكبر من صفر.'))
            if v.voucher_type == 'reward' and not v.reward_id:
                raise ValidationError(_('يجب اختيار المكافأة للكوبون من نوع مكافأة محددة.'))

    def action_validate(self):
        for v in self:
            if v.state != 'draft':
                continue
            v.write({'state': 'valid'})

    def action_open_use_wizard(self):
        """فتح معالج استخدام الكوبون لاختيار العميل."""
        self.ensure_one()
        if self.state != 'valid':
            raise ValidationError(_('يمكن استخدام الكوبون فقط عندما تكون حالته «صالح للاستخدام».'))
        return {
            'type': 'ir.actions.act_window',
            'name': _('استخدام الكوبون'),
            'res_model': 'loyalty.use.voucher.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_voucher_id': self.id},
        }

    def action_use(self, partner_id):
        """ استدعاء من وizard أو من مكان الاستبدال. يتحقق من الصلاحية ثم يمنح النقاط أو يسجل الاستبدال. """
        self.ensure_one()
        if self.state != 'valid':
            raise ValidationError(_('هذا الكوبون غير صالح للاستخدام.'))
        partner = self.env['res.partner'].browse(partner_id)
        if not partner:
            raise ValidationError(_('يجب تحديد العميل.'))
        from datetime import date
        today = date.today()
        if self.valid_from and self.valid_from > today:
            raise ValidationError(_('الكوبون لم يبدأ بعد.'))
        if self.valid_until and self.valid_until < today:
            self.write({'state': 'expired'})
            raise ValidationError(_('انتهت صلاحية الكوبون.'))
        if self.voucher_type == 'points' and self.points_amount:
            self.env['loyalty.point.transaction'].create({
                'partner_id': partner.id,
                'program_id': self.program_id.id,
                'points': self.points_amount,
                'type': 'adjust',
                'state': 'done',
                'note': 'نقاط من كوبون: %s' % self.code,
            })
        elif self.voucher_type == 'reward' and self.reward_id:
            redemption = self.env['loyalty.redemption'].create({
                'partner_id': partner.id,
                'reward_id': self.reward_id.id,
                'points_used': self.reward_id.points_required,
                'state': 'draft',
                'note': 'استبدال من كوبون: %s' % self.code,
            })
            redemption.action_confirm()
        self.write({
            'state': 'used',
            'partner_id': partner.id,
            'use_date': fields.Datetime.now(),
        })
        return True
