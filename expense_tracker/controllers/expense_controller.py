import json
from odoo import http
from odoo.http import request


class ExpenseDashboardController(http.Controller):
    """
    JSON endpoints consumed by the OWL dashboard component.

    Odoo controllers work like Flask routes — @http.route defines
    the URL, and we return JSON data to the frontend.
    """

    @http.route(
        '/expense_tracker/dashboard_data',
        type='json',
        auth='user',
        methods=['POST'],
    )
    def get_dashboard_data(self):
        """
        Returns summary statistics for the expense dashboard:
        - Total expenses by state
        - Monthly totals for the current year
        - Top categories by spend
        - Department breakdown
        """
        ExpenseClaim = request.env['expense.claim']

        # --- State summary ---
        states = ['draft', 'submitted', 'approved', 'rejected', 'paid']
        state_counts = {}
        state_amounts = {}
        for state in states:
            records = ExpenseClaim.search([('state', '=', state)])
            state_counts[state] = len(records)
            state_amounts[state] = sum(records.mapped('amount'))

        # --- Monthly totals (current year) ---
        from datetime import date
        current_year = date.today().year
        monthly_data = []
        for month in range(1, 13):
            records = ExpenseClaim.search([
                ('date', '>=', f'{current_year}-{month:02d}-01'),
                ('date', '<=', f'{current_year}-{month:02d}-31'),
                ('state', 'in', ['approved', 'paid']),
            ])
            monthly_data.append({
                'month': month,
                'total': sum(records.mapped('amount')),
                'count': len(records),
            })

        # --- Top categories ---
        categories = request.env['expense.category'].search([])
        category_data = []
        for cat in categories:
            approved = ExpenseClaim.search([
                ('category_id', '=', cat.id),
                ('state', 'in', ['approved', 'paid']),
            ])
            if approved:
                category_data.append({
                    'name': cat.name,
                    'total': sum(approved.mapped('amount')),
                    'count': len(approved),
                })
        category_data.sort(key=lambda x: x['total'], reverse=True)

        # --- Department breakdown ---
        departments = request.env['hr.department'].search([])
        dept_data = []
        for dept in departments:
            records = ExpenseClaim.search([
                ('department_id', '=', dept.id),
                ('state', 'in', ['approved', 'paid']),
            ])
            if records:
                dept_data.append({
                    'name': dept.name,
                    'total': sum(records.mapped('amount')),
                    'count': len(records),
                })

        return {
            'state_counts': state_counts,
            'state_amounts': state_amounts,
            'monthly_data': monthly_data,
            'category_data': category_data[:5],   # top 5
            'dept_data': dept_data,
        }
