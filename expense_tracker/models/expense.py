from odoo import models, fields, api, exceptions
from odoo.tools.translate import _
from datetime import date


class ExpenseClaim(models.Model):
    _name = 'expense.claim'
    _description = 'Expense Claim'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(
        string='Expense Reference',
        required=True,
        copy=False,
        default=lambda self: _('New'),
        tracking=True,
    )
    employee_name = fields.Char(
        string='Employee Name',
        required=True,
        tracking=True,
        default=lambda self: self.env.user.name,
    )
    department = fields.Char(
        string='Department',
        tracking=True,
    )
    category_id = fields.Many2one(
        comodel_name='expense.category',
        string='Category',
        required=True,
        tracking=True,
    )
    description = fields.Text(
        string='Description',
        required=True,
    )
    date = fields.Date(
        string='Expense Date',
        required=True,
        default=fields.Date.today,
        tracking=True,
    )
    amount = fields.Float(
        string='Amount (EUR)',
        required=True,
        digits=(10, 2),
        tracking=True,
    )
    receipt_file = fields.Binary(
        string='Receipt',
        attachment=True,
    )
    receipt_filename = fields.Char(string='Receipt Filename')

    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('submitted', 'Submitted'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
            ('paid', 'Paid'),
        ],
        string='Status',
        default='draft',
        required=True,
        tracking=True,
        copy=False,
    )

    manager_id = fields.Many2one(
        comodel_name='res.users',
        string='Reviewed By',
        readonly=True,
        tracking=True,
        copy=False,
    )
    review_note = fields.Text(
        string='Review Note',
        copy=False,
    )
    review_date = fields.Datetime(
        string='Review Date',
        readonly=True,
        copy=False,
    )

    days_pending = fields.Integer(
        string='Days Pending',
        compute='_compute_days_pending',
    )

    @api.depends('date', 'state')
    def _compute_days_pending(self):
        today = date.today()
        for record in self:
            if record.state == 'submitted' and record.date:
                record.days_pending = (today - record.date).days
            else:
                record.days_pending = 0

    @api.onchange('amount')
    def _onchange_amount(self):
        if self.amount and self.amount > 5000:
            return {
                'warning': {
                    'title': _('High Amount Warning'),
                    'message': _('This expense exceeds 5,000. Please attach receipts.'),
                }
            }

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'expense.claim'
                ) or _('New')
        return super().create(vals_list)

    @api.constrains('amount')
    def _check_amount_positive(self):
        for record in self:
            if record.amount <= 0:
                raise exceptions.ValidationError(
                    _('Expense amount must be greater than zero.')
                )

    def action_submit(self):
        for record in self:
            if record.state != 'draft':
                raise exceptions.UserError(_('Only draft expenses can be submitted.'))
            record.state = 'submitted'
            record.message_post(body=_('Expense submitted for approval.'), subtype_xmlid='mail.mt_note')

    def action_approve(self):
        for record in self:
            if record.state != 'submitted':
                raise exceptions.UserError(_('Only submitted expenses can be approved.'))
            record.write({
                'state': 'approved',
                'manager_id': self.env.uid,
                'review_date': fields.Datetime.now(),
            })
            record.message_post(body=_('Approved by %s.') % self.env.user.name, subtype_xmlid='mail.mt_note')

    def action_reject(self):
        for record in self:
            if record.state != 'submitted':
                raise exceptions.UserError(_('Only submitted expenses can be rejected.'))
            record.write({
                'state': 'rejected',
                'manager_id': self.env.uid,
                'review_date': fields.Datetime.now(),
            })
            record.message_post(body=_('Rejected by %s.') % self.env.user.name, subtype_xmlid='mail.mt_note')

    def action_mark_paid(self):
        for record in self:
            if record.state != 'approved':
                raise exceptions.UserError(_('Only approved expenses can be marked as paid.'))
            record.state = 'paid'
            record.message_post(body=_('Expense reimbursed.'), subtype_xmlid='mail.mt_note')

    def action_reset_draft(self):
        for record in self:
            if record.state != 'rejected':
                raise exceptions.UserError(_('Only rejected expenses can be reset.'))
            record.state = 'draft'
