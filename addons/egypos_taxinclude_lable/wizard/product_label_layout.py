from odoo import fields, models


class ProductLabelLayout(models.TransientModel):
    _inherit = 'product.label.layout'

    print_format = fields.Selection(selection_add=[
        ('zplxprice_taxinc', 'ZPL Labels (Tax Included Price)'),
    ], ondelete={'zplxprice_taxinc': 'set default'})

    def _prepare_report_data(self):
        xml_id, data = super()._prepare_report_data()
        data.setdefault('use_tax_included_price', False)
        if self.print_format == 'zplxprice_taxinc':
            xml_id = 'egypos_taxinclude_lable.label_product_product_taxinc'
            data['use_tax_included_price'] = True
        return xml_id, data
