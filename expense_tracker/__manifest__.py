{
    'name': 'Smart Expense Tracker',
    'version': '17.0.1.0.0',
    'summary': 'Manage employee expense claims with approval workflow and analytics',
    'category': 'Human Resources',
    'author': 'Vandana K H',
    'license': 'LGPL-3',

    'depends': [
        'base',
        'mail',
        'web',
    ],

    'data': [
        'security/ir.model.access.csv',
        'security/expense_security.xml',
        'data/expense_category_data.xml',
        'views/expense_views.xml',
        'views/expense_dashboard_views.xml',
        'views/expense_menu.xml',
    ],

    'assets': {
        'web.assets_backend': [
            'expense_tracker/static/src/css/expense_dashboard.css',
            'expense_tracker/static/src/xml/expense_dashboard.xml',
            'expense_tracker/static/src/js/expense_dashboard.js',
        ],
    },

    'installable': True,
    'application': True,
    'auto_install': False,
}
