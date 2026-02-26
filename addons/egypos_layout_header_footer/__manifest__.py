{
    'name': 'EGYPOS Report Header Footer Image',
    'version': '19.0.1.0.0',
    'summary': 'Use custom images for report header and footer with Odoo standard layouts',
    'category': 'Reports',
    'author': 'EGYPOS',
    'depends': ['base', 'web', 'l10n_sa'],
    'data': [
        'views/base_document_layout_views.xml',
        'views/report_templates.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
}
