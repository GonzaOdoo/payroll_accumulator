from odoo import fields, models
from dateutil.relativedelta import relativedelta
import logging

_logger = logging.getLogger(__name__)
class HrPayrollAccumulatorType(models.Model):
    _name = "hr.payroll.accumulator.type"
    _description = "Tipo de acumulador de nómina"
    _order = "name"

    name = fields.Char(
        string="Nombre",
        required=True,
    )

    code = fields.Char(
        string="Código",
        required=True,
        index=True,
    )

    active = fields.Boolean(
        default=True,
    )

    period = fields.Selection(
        [
            ("year", "Año"),
            ("six_months", "Últimos 6 meses"),
        ],
        string="Período",
        required=True,
        default="year",
    )

    rule_ids = fields.Many2many(
        "hr.salary.rule",
        "hr_payroll_accumulator_type_rule_rel",
        "accumulator_type_id",
        "rule_id",
        string="Reglas salariales",
        help="Reglas cuyos importes alimentan este acumulador.",
    )

    _sql_constraints = [
        (
            "code_unique",
            "unique(code)",
            "El código del acumulador debe ser único.",
        ),
    ]


    def get_amount(self, employee, date_to):
        #self.ensure_one()
        _logger.info("Searching for amount")
        if self.period == "year":
            accumulator = self.env["hr.payroll.accumulator"].search([
                ("employee_id", "=", employee.id),
                ("accumulator_type_id", "=", self.id),
                ("year", "=", date_to.year),
            ], limit=1)
    
            return accumulator.stored_amount if accumulator else 0.0
    
        if self.period == "six_months":
            date_from = date_to - relativedelta(months=6)
            _logger.info(date_from)
            _logger.info(date_to)
            payslips = self.env["hr.payslip"].search([
                ("employee_id", "=", employee.id),
                ("date_to", ">=", date_from),
                ("date_to", "<=", date_to),
                ("state", "in", ["paid","done"]),
            ])
            _logger.info(payslips)
            amount = 0.0
            _logger.info(amount)
            for payslip in payslips:
                lines = payslip.line_ids.filtered(
                    lambda line:
                        line.salary_rule_id in self.rule_ids
                )
    
                amount += sum(lines.mapped("total"))
    
            return amount
    
        return 0.0