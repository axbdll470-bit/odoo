from odoo import models


class IrBinary(models.AbstractModel):
    _inherit = 'ir.binary'

    def _find_record_check_access(self, record, access_token, field):
        """ Allow to read binary fields from the model "print.product.label.section". """
        if record._name == 'print.product.label.section':
            return record.sudo()

        return super(IrBinary, self)._find_record_check_access(record, access_token, field=field)
