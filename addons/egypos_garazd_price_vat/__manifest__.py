{
    "name": "Garazd Label VAT Price",
    "version": "19.0.1.0.0",
    "category": "Extra Tools",
    "summary": "Add VAT-inclusive price section to Garazd label templates",
    'author': 'EGYPOS, Ali Elnagar',
    'price': 25,
    'currency': 'EUR',
    'support': 'ali.aa.elnagar@gmail.com',
    'license': 'OPL-1',
    "depends": [
        "garazd_product_label",
        "garazd_label_builder",
    ],
    "data": [
        "views/print_product_label_section_views.xml",
    ],
    "installable": True,
    "application": False,
}
