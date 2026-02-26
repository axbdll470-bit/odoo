# -*- coding: utf-8 -*-

{
    'name': 'Cairo Report Font',
    'version': '1.0.0',
    'summary': 'Add Cairo to the document layout font list',
    'category': 'Reports',
    'author': 'EGYPOS, Ali Elnagar +201003240063',
    'price': 10,
    'currency': 'EUR',
    'support ': 'ali.aa.elnagar@gmail.com',
    'depends': ['base', 'web'],
    'assets': {
        'web.report_assets_common': [
            'egypos_cairo_font/static/src/scss/egypos_cairo_font.scss',
        ],
    },
    'license': 'OPL-1',
    'installable': True,
}
