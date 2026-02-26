# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

{
    'name': 'EgyPOS Car Services',
    'version': '19.0.1.7.0',
    'category': 'Services/Fleet',
    'summary': 'Complete car workshop management system',
    'author': 'EGYPOS, Ali Elnagar +201003240063',
    'price': 1000,
    'currency': 'EUR',
    'support ': 'ali.aa.elnagar@gmail.com',
    'description': """
Car Workshop Management
=======================
Comprehensive solution for managing car services, maintenance, and repairs.

    """,
    'depends': [
        'base',
        'sale_management',
        'sale_stock',
        'account',
        'stock',
        'mail',
        'hr',
        'purchase',
    ],
    'data': [
        # Security
        'security/car_services_security.xml',
        'security/ir.model.access.csv',

        # Sequences
        'data/car_service_sequence.xml',

        # Data - Vehicle brands and models
        'data/vehicle_brands_data.xml',
        'data/vehicle_models_data.xml',
        'data/vehicle_attributes_data.xml',
        # 'data/service_type_data.xml',  # Removed - using products instead
        'data/service_checklist_category_data.xml',  # Default checklist categories
        'data/checklist_template_data.xml',  # Service checklist templates
        'data/maintenance_rule_data.xml',
        'data/country_active_init.xml',

        # Views - Vehicle management
        'views/workshop_vehicle_brand_views.xml',
        'views/workshop_vehicle_model_views.xml',
        'views/vehicle_oil_guide_views.xml',
        'views/workshop_vehicle_views.xml',
        'views/workshop_vehicle_attribute_views.xml',
        'views/res_country_views.xml',

        # Views - Partner/Customer management
        'views/res_partner_views.xml',
        'views/res_partner_workshop_views.xml',

        # Views - Service management
        'views/car_service_views.xml',
        'views/service_checklist_views.xml',
        'views/service_checklist_template_views.xml',
        'views/service_checklist_category_views.xml',
        'views/maintenance_rule_views.xml',
        'views/sale_order_views.xml',
        'views/account_move_views.xml',
        'views/product_views.xml',
        'views/car_service_dashboard_views.xml',
        'views/menu_views.xml',

        # Wizards
        'wizard/create_service_wizard_views.xml',
        'wizard/daily_report_wizard_views.xml',

        # Reports
        'report/service_report_templates.xml',
        'report/sale_order_report.xml',
        'report/invoice_report.xml',
        'report/daily_report.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'egypos_car_services/static/src/scss/car_service_form.scss',
            'egypos_car_services/static/src/scss/license_plate.scss',
            'egypos_car_services/static/src/scss/plate_color_field.scss',
            'egypos_car_services/static/src/scss/color_circle_field.scss',
            'egypos_car_services/static/src/scss/priority_flag_field.scss',
            'egypos_car_services/static/src/scss/dashboard/car_service_dashboard.scss',
            'egypos_car_services/static/src/scss/dashboard/vehicle_oil_dashboard.scss',
            'egypos_car_services/static/src/js/fields/plate_color_field.js',
            'egypos_car_services/static/src/xml/plate_color_field.xml',
            'egypos_car_services/static/src/js/fields/color_circle_field.js',
            'egypos_car_services/static/src/xml/color_circle_field.xml',
            'egypos_car_services/static/src/js/fields/priority_flag_field.js',
            'egypos_car_services/static/src/xml/priority_flag_field.xml',
            'egypos_car_services/static/src/js/dashboard/car_service_dashboard.js',
            'egypos_car_services/static/src/xml/dashboard/car_service_dashboard.xml',
            'egypos_car_services/static/src/js/dashboard/vehicle_oil_dashboard.js',
            'egypos_car_services/static/src/xml/dashboard/vehicle_oil_dashboard.xml',
        ],
    },
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'OPL-1',
    'post_init_hook': 'post_init_hook',
}
