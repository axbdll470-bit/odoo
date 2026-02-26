# Copyright © 2024 Garazd Creation (https://garazd.biz)
# @author: Yurii Razumovskyi (support@garazd.biz)
# @author: Iryna Razumovska (support@garazd.biz)
# License OPL-1 (https://www.odoo.com/documentation/17.0/legal/licenses.html).

from odoo import fields, models


class PrintProductLabelPreview(models.TransientModel):
    _name = "print.product.label.preview"
    _description = "Preview Labels in PDF"

    label_pdf = fields.Binary(string='PDF', readonly=True)
