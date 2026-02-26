from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    egypos_alternative_product_ids = fields.Many2many(
        'product.template',
        'egypos_product_template_alternative_rel',
        'src_id',
        'dest_id',
        string='Alternative Products (Template)',
        help='Suggest these products if this product is out of stock.'
    )

    @api.constrains('egypos_alternative_product_ids')
    def _check_no_self_alternative_template(self):
        for template in self:
            if template in template.egypos_alternative_product_ids:
                raise ValidationError(_("A product template cannot be an alternative to itself."))

class ProductProduct(models.Model):
    _inherit = 'product.product'

    egypos_alternative_variant_ids = fields.Many2many(
        'product.product',
        'egypos_product_alternative_rel',
        'src_id',
        'dest_id',
        string='Alternative Variants',
        help='Specific alternative variants for this product.'
    )

    @api.constrains('egypos_alternative_variant_ids')
    def _check_no_self_alternative_variant(self):
        for product in self:
            if product in product.egypos_alternative_variant_ids:
                raise ValidationError(_("A product variant cannot be an alternative to itself."))

    def get_egypos_alternatives(self):
        """Returns a recordset of alternative products combining template and variant level alternatives."""
        self.ensure_one()
        # Get template alternatives (convert to variants if needed? Usually we suggest specific variants)
        # If template has alternatives, we might pick the first variant of those templates, or all variants?
        # Let's return product.product records.
        
        alternatives = self.egypos_alternative_variant_ids
        
        # Add template-level alternatives
        # We need to find variants of the alternative templates.
        # If a template is an alternative, suggests its variants.
        if self.egypos_alternative_product_ids:
            # This is simple: get all variants of these templates
            template_alternatives = self.egypos_alternative_product_ids.mapped('product_variant_ids')
            alternatives |= template_alternatives
            
        return alternatives

    def get_egypos_alternatives_data(self):
        """Returns list of alternatives with basic data for the JS dialog."""
        # Start by getting recordset
        alternatives = self.get_egypos_alternatives()
        
        # Determine strict set of fields needed
        # We need id, display_name, qty_available (On Hand), virtual_available (Forecast)
        # Note: image_128 is accessed via URL, no need to read.
        
        data = []
        for alt in alternatives:
            data.append({
                'id': alt.id,
                'display_name': alt.display_name,
                'qty_available': alt.qty_available,
                'virtual_available': alt.virtual_available,
            })
        return data
