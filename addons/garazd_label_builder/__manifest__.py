# Copyright © 2025 Garazd Creation (https://garazd.biz)
# @author: Yurii Razumovskyi (support@garazd.biz)
# @author: Iryna Razumovska (support@garazd.biz)
# License OPL-1 (https://www.odoo.com/documentation/master/legal/licenses.html#odoo-apps).

{
    'name': 'Odoo Label Builder Start Edition',
    'version': '19.0.1.0.5',
    'category': 'Extra Tools',
    'author': 'Garazd Creation',
    'website': 'https://garazd.biz/shop/odoo-label-builder-start-320',
    'license': 'OPL-1',
    'summary': 'Odoo Product Label Builder | Barcode Labels | QR code Labels | Dymo Label | Direct Print | IoT Box Support | Label Printing',
    'images': ['static/description/banner.gif', 'static/description/icon.png'],
    'live_test_url': 'https://garazd.biz/r/Xhy',
    'depends': [
        'garazd_product_label',
    ],
    'data': [
        'security/ir.model.access.csv',
        'report/product_label_reports.xml',
        'report/product_label_templates.xml',
        'data/ir_config_parameter_data.xml',
        'data/print_label_type_data.xml',
        'data/print_product_label_template_data.xml',
        'data/print_product_label_section_data.xml',
        'wizard/print_product_label_template_add_views.xml',
        'wizard/print_product_label_preview_views.xml',
        'wizard/print_product_label_views.xml',
        'wizard/product_label_layout_views.xml',
        'views/print_product_label_template_views.xml',
        'views/print_product_label_section_views.xml',
        'views/templates.xml',
        'views/res_users_views.xml',
        'views/res_config_settings_views.xml',
        'views/print_label_type_views.xml',
    ],
    'demo': [
        'data/product_demo.xml',
        'data/product_pricelist_demo.xml',
        'data/res_company_demo.xml',
    ],
    'price': 123.25,
    'currency': 'EUR',
    'support': 'support@garazd.biz',
    'application': True,
    'installable': True,
    'auto_install': False,
}
