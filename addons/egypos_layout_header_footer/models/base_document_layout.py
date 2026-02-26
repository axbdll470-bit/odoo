from odoo import api, fields, models


class BaseDocumentLayout(models.TransientModel):
    _inherit = 'base.document.layout'

    use_report_header_image = fields.Boolean(related='company_id.use_report_header_image', readonly=False)
    report_header_image = fields.Image(related='company_id.report_header_image', readonly=False)
    use_report_footer_image = fields.Boolean(related='company_id.use_report_footer_image', readonly=False)
    report_footer_image = fields.Image(related='company_id.report_footer_image', readonly=False)
    show_zatca_qr_header = fields.Boolean(related='company_id.show_zatca_qr_header', readonly=False)

    @api.depends(
        'report_layout_id',
        'logo',
        'font',
        'primary_color',
        'secondary_color',
        'report_header',
        'use_report_header_image',
        'report_header_image',
        'show_zatca_qr_header',
        'report_footer',
        'use_report_footer_image',
        'report_footer_image',
        'layout_background',
        'layout_background_image',
        'company_details',
    )
    def _compute_preview(self):
        super()._compute_preview()
