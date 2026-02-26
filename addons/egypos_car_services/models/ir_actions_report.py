# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models


class IrActionsReport(models.Model):
    _inherit = 'ir.actions.report'

    def report_action(self, docids, data=None, config=True):
        self.ensure_one()

        if self.report_name in (
            'egypos_car_services.report_car_service_invoice_wrapper',
            'egypos_car_services.report_car_service_sale_order_wrapper',
            'egypos_car_services.report_car_service_document',
        ):
            if isinstance(docids, models.Model):
                records = docids
            else:
                if isinstance(docids, int):
                    docids = [docids]
                records = self.env[self.model].browse(
                    docids or self.env.context.get('active_ids', [])
                )

            if records:
                partner = records[0].partner_id if 'partner_id' in records[0]._fields else False
                lang = (
                    (partner.lang or partner.commercial_partner_id.lang) if partner else False
                ) or self.env.user.lang
                if (lang or '').split('_')[0] == 'ar':
                    lang = 'ar_001'
                return super(IrActionsReport, self.with_context(lang=lang)).report_action(
                    docids, data=data, config=config
                )

        return super().report_action(docids, data=data, config=config)
