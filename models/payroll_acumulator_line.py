from odoo import fields, models


class HrPayrollAccumulatorLine(models.Model):
    _name = "hr.payroll.accumulator.line"
    _description = "Detalle de acumulación de nómina"
    _order = "date_to desc, id desc"

    accumulator_id = fields.Many2one(
        "hr.payroll.accumulator",
        string="Acumulador",
        required=True,
        index=True,
        ondelete="cascade",
    )

    payslip_id = fields.Many2one(
        "hr.payslip",
        string="Recibo",
        required=True,
        index=True,
        ondelete="restrict",
    )

    date_to = fields.Date(
        string="Fecha final",
        related="payslip_id.date_to",
        store=True,
    )

    year = fields.Integer(
        string="Año",
        required=True,
        index=True,
    )

    month = fields.Integer(
        string="Mes",
        required=True,
        index=True,
    )

    amount = fields.Float(
        string="Importe acumulado",
        required=True,
    )

    _sql_constraints = [
        (
            "accumulator_payslip_unique",
            "unique(accumulator_id, payslip_id)",
            "Este recibo ya fue registrado en el acumulador.",
        ),
    ]