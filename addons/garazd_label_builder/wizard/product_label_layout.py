# Copyright © 2024 Garazd Creation (https://garazd.biz)
# @author: Yurii Razumovskyi (support@garazd.biz)
# @author: Iryna Razumovska (support@garazd.biz)
# License OPL-1 (https://www.odoo.com/documentation/16.0/legal/licenses.html).

from typing import Dict

from odoo import _, api, Command, fields, models
from odoo.exceptions import UserError


class ProductLabelLayout(models.TransientModel):
    _inherit = 'product.label.layout'

    @api.model
    def default_get(self, fields_list):
        # flake8: noqa: E501
        default_vals = super(ProductLabelLayout, self).default_get(fields_list)
        if 'garazd_label_template_id' not in default_vals:
            label_template = self.env.user.print_label_template_id or self.env['print.product.label.template'].search([], limit=1)
            default_vals['garazd_label_template_id'] = label_template.id
        default_vals['garazd_allowed_template_ids'] = [Command.set(self.env['print.product.label.template']._get_user_allowed_templates().ids)]
        return default_vals

    print_format = fields.Selection(
        selection_add=[('garazd_label', 'Builder Labels')],
        ondelete={'garazd_label': 'set default'},
    )
    garazd_label_template_id = fields.Many2one(
        comodel_name='print.product.label.template',
        string='Label Template',
    )
    garazd_allowed_template_ids = fields.Many2many(
        comodel_name='print.product.label.template',
        compute='_compute_garazd_allowed_template_ids',
        string='Allowed Templates',
        help='Technical field to restrict allowed for the current user templates.',
    )

    @api.depends_context('uid')
    @api.depends('print_format')
    def _compute_garazd_allowed_template_ids(self):
        if self.print_format == 'garazd_label':
            allowed_templates = self.env['print.product.label.template']._get_user_allowed_templates()
            self.garazd_allowed_template_ids = [Command.set(allowed_templates.ids)]
        else:
            self.garazd_allowed_template_ids = False

    def _print_label_extra_context(self) -> Dict:
        """ Add extra context for the print report. Method to override."""
        self.ensure_one()
        return {}

    def _prepare_report_data(self):
        xml_id, data = super(ProductLabelLayout, self)._prepare_report_data()

        if self.print_format != 'garazd_label':
            return xml_id, data

        xml_id = 'garazd_product_label.action_report_product_label_from_template'

        template = self.garazd_label_template_id
        if not template:
            raise UserError(_('Specify custom label template.'))

        if (
                'move_ids' in self.env['product.label.layout']._fields and self['move_ids']
                # If the "garazd_product_label_picking" and "stock" modules are installed
                and 'picking_id' in self.env['print.product.label.line']._fields
        ):
            # Change a model to the "stock.picking"
            model_name = 'stock.picking'
            model_ids = self['move_ids'].mapped('picking_id').ids
            qty = self.custom_quantity if self.move_quantity == 'custom' else None

        else:
            model_name = 'product.template' if self.product_tmpl_ids else 'product.product'
            model_ids = self.product_tmpl_ids.ids if self.product_tmpl_ids else self.product_ids.ids
            qty = self.custom_quantity

        wizard = self.env['print.product.label'].with_context(**{
            'active_model': model_name,
            f'default_{model_name.replace(".", "_")}_ids': model_ids,
        }).create({
            'report_id': self.env.ref('garazd_product_label.action_report_product_label_from_template').id,
            'template_id': template.id,
        })

        if qty:
            wizard.label_ids.write({'qty': qty, 'qty_initial': qty})
        labels = wizard.get_labels_to_print()

        data = {
            'doc_ids': labels.ids,
            'data': wizard._get_label_data().get('data', {}),
        }

        return xml_id, data
