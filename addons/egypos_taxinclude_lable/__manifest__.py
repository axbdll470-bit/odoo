# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

{
    'name': 'EgyPOS Tax-Included Labels',
    'version': '19.0.1.0.0',
    'category': 'Sales/Point of Sale',
    'author': 'EGYPOS, Ali Elnagar +201003240063',
    'price': 1000,
    'currency': 'EUR',
    'support ': 'ali.aa.elnagar@gmail.com',
    'summary': 'Add tax-included price field on products and use it on custom ZPL labels.',
    'depends': [
        'product',
        'stock',
        'account',
    ],
    'data': [
        'report/product_label_templates.xml',
        'data/product_label_templates.xml',
        'views/product_template_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'OPL-1',
}
