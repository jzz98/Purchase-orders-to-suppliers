# -*- coding: utf-8 -*-
{
    "name": "Orders",
    "version": "1.0",
    "depends": ["base", "web"],
    "data": [
        'security/ir.model.access.csv',
        'views/providerView.xml',
        'views/productView.xml',
        'views/ordersView.xml',
        'views/menus.xml'    
    ],
    "installable": True,
    "application": True,
}
