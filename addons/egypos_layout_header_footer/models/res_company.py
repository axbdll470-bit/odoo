from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    use_report_header_image = fields.Boolean(
        string='Use Header Image',
        help='Replace the default report header with a custom image.',
    )
    report_header_image = fields.Image(
        string='Header Image',
        help='Image used as the report header when enabled.',
    )
    use_report_footer_image = fields.Boolean(
        string='Use Footer Image',
        help='Replace the default report footer with a custom image.',
    )
    report_footer_image = fields.Image(
        string='Footer Image',
        help='Image used as the report footer when enabled.',
    )
    show_zatca_qr_header = fields.Boolean(
        string='Show ZATCA QR in Header',
        help='Show ZATCA QR in report header and hide default QR block in invoice body.',
    )
