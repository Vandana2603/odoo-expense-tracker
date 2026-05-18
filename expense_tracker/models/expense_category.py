from odoo import models, fields


class ExpenseCategory(models.Model):
    """
    Represents a category for grouping expenses.
    e.g. Travel, Meals, Equipment, Training
    """
    _name = 'expense.category'
    _description = 'Expense Category'
    _order = 'name asc'

    name = fields.Char(
        string='Category Name',
        required=True,
        help='Name of the expense category'
    )
    description = fields.Text(
        string='Description',
        help='Optional description for this category'
    )
    color = fields.Integer(
        string='Color Index',
        default=0,
        help='Color used in kanban view'
    )
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Set to false to archive the category'
    )
    expense_ids = fields.One2many(
        comodel_name='expense.claim',
        inverse_name='category_id',
        string='Expenses'
    )
    expense_count = fields.Integer(
        string='Expense Count',
        compute='_compute_expense_count',
        store=False
    )

    def _compute_expense_count(self):
        for category in self:
            category.expense_count = len(category.expense_ids)
