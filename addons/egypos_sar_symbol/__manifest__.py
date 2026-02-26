
{
    'name': 'Saudi Riyal Symbol',
    'version': '19.0.1.1.0',
    'category': 'Accounting',
    'author': 'EGYPOS, Ali Elnagar +201003240063',
    'summary': 'Adds the Saudi Riyal (SAR) currency symbol font and styling.- \uE900 (the “” character).',
    'depends': ['account'],
    'price': 15,
    'currency': 'EUR',
    'license': 'OPL-1',
    'support': 'ali.aa.elnagar@gmail.com',
    'data': [],
    'assets': {
        'web.assets_backend': [
            'egypos_sar_symbol/static/src/css/style.css',
        ],
        'web.assets_frontend': [
            'egypos_sar_symbol/static/src/css/style.css',
        ],
        'web.report_assets_common': [
            'egypos_sar_symbol/static/src/css/report.css',
        ],
        'web.report_assets_pdf': [
            'egypos_sar_symbol/static/src/css/report.css',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'auto_install': False,
    'application': False,
}
