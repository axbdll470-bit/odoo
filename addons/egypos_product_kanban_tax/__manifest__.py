# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

{
    'name': 'EgyPOS Product Kanban Tax Price',
    'version': '19.0.1.0.0',
    'category': 'Sales/Product',
    'author': 'EGYPOS, Ali Elnagar +201003240063',
    'summary': 'Show product price on the kanban view (no tax added).',
    'price': 30,
    'currency': 'EUR',
    'support ': 'ali.aa.elnagar@gmail.com',
    'depends': [
        'product',
        'account',
        'egypos_car_services',
    ],
    'data': [
        'views/product_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'OPL-1',
}
