# -*- coding: utf-8 -*-
{
    'name': 'برنامج الولاء - نقاط وعروض وخدمات مجانية',
    'version': '19.0.1.0.0',
    'category': 'Sales/Sales',
    'summary': 'Loyalty Program - نقاط، عروض، خدمات مجانية - شبيه بونات',
    'description': """
برنامج ولاء للعملاء
====================
- تراكم النقاط مع كل عملية شراء أو خدمة
- استبدال النقاط بعروض أو خدمات مجانية
- مكافآت قابلة للتخصيص (خصم، خدمة مجانية، منتج)
- تكامل مع خدمة السيارات والمبيعات
    """,
    'author': 'Samx',
    'depends': [
        'base',
        'sale_management',
        'account',
        'egypos_car_services',
    ],
    'data': [
        'security/loyalty_security.xml',
        'security/ir.model.access.csv',
        'data/loyalty_sequence.xml',
        'data/loyalty_program_data.xml',
        'views/loyalty_program_views.xml',
        'views/loyalty_extended_views.xml',
        'views/loyalty_reward_views.xml',
        'views/loyalty_transaction_views.xml',
        'views/loyalty_redemption_views.xml',
        'views/res_partner_views.xml',
        'views/loyalty_menus.xml',
        'wizard/use_voucher_wizard_views.xml',
        'views/account_move_views.xml',
        'report/report_invoice_loyalty.xml',
        'report/report_car_service_invoice_loyalty.xml',
        'views/sale_order_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
