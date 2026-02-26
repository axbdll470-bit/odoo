from odoo import models


class ReportTaxIncludedProductLabel(models.AbstractModel):
    _name = 'report.egypos_taxinclude_lable.label_product_taxinc_view'
    _description = 'Product Label (ZPL - Tax Included Price)'
    _inherit = 'report.stock.label_product_product_view'
