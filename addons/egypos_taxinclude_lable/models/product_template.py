from odoo import models, _
from odoo.exceptions import UserError


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    def action_print_barcode_label(self):
        """Open print labels wizard from product form"""
        self.ensure_one()
        
        # Check if product has a barcode
        if not self.barcode:
            raise UserError(_('Please set a barcode for this product before printing.'))
        
        # Return action to open the print labels wizard
        return {
            'name': _('Print Product Labels'),
            'type': 'ir.actions.act_window',
            'res_model': 'product.label.layout',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_product_tmpl_ids': self.ids,
                'default_move_line_ids': [],
                'default_picking_quantity': 'custom',
                'default_print_format': 'zplxprice_taxinc',  # Pre-select ZPL tax-included format
            },
        }



class ProductProduct(models.Model):
    _inherit = 'product.product'

    def action_print_barcode_label(self):
        """Open print labels wizard from product variant form"""
        self.ensure_one()
        
        # Check if product has a barcode
        if not self.barcode:
            raise UserError(_('Please set a barcode for this product before printing.'))
        
        # Return action to open the print labels wizard
        return {
            'name': _('Print Product Labels'),
            'type': 'ir.actions.act_window',
            'res_model': 'product.label.layout',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_product_ids': self.ids,
                'default_move_line_ids': [],
                'default_picking_quantity': 'custom',
                'default_print_format': 'zplxprice_taxinc',  # Pre-select ZPL tax-included format
            },
        }

