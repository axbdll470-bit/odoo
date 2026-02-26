{
    'name': 'Egypos Alternative Product Sales',
    'version': '1.0',
    'category': 'Sales',
    'summary': 'Suggest alternative products in Sales Orders',
    'description': """
        Adds functionality to suggest alternative products in Sales Orders.
        - Define alternative products on Product Template and Variants.
        - "+" button on Sales Order Lines to select alternatives.
        - Auto-popup for products with low stock (Red forecast).
    """,
    'author': 'Egypos',
    'depends': ['sale_management', 'stock', 'sale_stock', 'egypos_car_services'],
    'data': [
        'security/ir.model.access.csv',
        'views/product_views.xml',
        'views/sale_order_views.xml',
        'views/car_service_views.xml',
        'wizard/alternative_product_wizard_view.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'egypos_alternative_product_sales/static/src/**/*',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
