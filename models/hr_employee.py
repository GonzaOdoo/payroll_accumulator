from odoo import fields, models


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    accumulator_ids = fields.One2many(
        "hr.payroll.accumulator",
        "employee_id",
        string="Acumuladores",
    )