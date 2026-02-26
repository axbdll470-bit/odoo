from odoo import api, models


class IrModelFields(models.Model):
    _inherit = 'ir.model.fields'
    _rec_names_search = ['name', 'model']  # add the "model" to search by the technical field name

    @api.depends('field_description', 'model')
    def _compute_display_name(self):
        """
        Show only field name without a model name for the 'print.product.label.line' fields.
        """
        # pylint: disable-msg=missing-return
        super(IrModelFields, self)._compute_display_name()
        print_label_fields = self.filtered(lambda lf: lf.model_id.model == 'print.product.label.line')
        for field in print_label_fields:
            field.display_name = field.field_description
