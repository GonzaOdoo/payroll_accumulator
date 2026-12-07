from odoo import api, fields, models
from dateutil.relativedelta import relativedelta


class HrPayrollAccumulator(models.Model):
    _name = "hr.payroll.accumulator"
    _description = "Acumulador de nómina"
    _order = "year desc, id desc"

    employee_id = fields.Many2one(
        "hr.employee",
        string="Empleado",
        required=True,
        index=True,
        ondelete="restrict",
    )
    
    accumulator_type_id = fields.Many2one(
        "hr.payroll.accumulator.type",
        string="Tipo de acumulador",
        required=True,
        index=True,
        ondelete="restrict",
    )

    year = fields.Integer(
        string="Año",
        required=True,
        index=True,
    )

    stored_amount = fields.Float(
        string="Importe acumulado",
        default=0.0,
    )

    amount = fields.Float(
        string="Importe",
        compute="_compute_amount",
    )

    company_id = fields.Many2one(
        "res.company",
        string="Compañía",
        required=True,
        default=lambda self: self.env.company,
        index=True,
    )

    period_display = fields.Char(
        string="Período",
        compute="_compute_period_display",
    )
    
    line_ids = fields.One2many(
        "hr.payroll.accumulator.line",
        "accumulator_id",
        string="Historial de acumulaciones",
    )
    @api.depends(
        "stored_amount",
        "accumulator_type_id.period",
    )
    def _compute_amount(self):
        for accumulator in self:
            if accumulator.accumulator_type_id.period == "year":
                accumulator.amount = accumulator.stored_amount
            else:
                accumulator.amount = accumulator.accumulator_type_id.get_amount(
                    accumulator.employee_id,
                    fields.Date.today(),
                )

    _sql_constraints = [
        (
            "employee_type_year_unique",
            "unique(employee_id, accumulator_type_id, year)",
            "Ya existe un acumulador para este empleado, tipo y año.",
        ),
    ]


    @api.depends(
        "year",
        "accumulator_type_id.period",
    )
    def _compute_period_display(self):
        for accumulator in self:
            if accumulator.accumulator_type_id.period == "six_months":
                accumulator.period_display = "Últimos 6 meses"
            else:
                accumulator.period_display = str(accumulator.year)