from odoo import fields, models


class HrPayslip(models.Model):
    _inherit = "hr.payslip"

    def action_payslip_done(self):
        result = super().action_payslip_done()
    
        self._generate_accumulators()
    
        return result

        
    def _generate_accumulators(self):
        Accumulator = self.env["hr.payroll.accumulator"]
        AccumulatorType = self.env["hr.payroll.accumulator.type"]
        AccumulatorLine = self.env["hr.payroll.accumulator.line"]
    
        for payslip in self:
            if not payslip.employee_id:
                continue
    
            accumulator_types = AccumulatorType.search([
                ("rule_ids", "in", payslip.line_ids.salary_rule_id.ids),
                ("active", "=", True),
            ])
    
            for accumulator_type in accumulator_types:
    
                # Buscar las líneas correspondientes a este acumulador.
                matching_lines = payslip.line_ids.filtered(
                    lambda line:
                        line.salary_rule_id in accumulator_type.rule_ids
                )
    
                amount = sum(matching_lines.mapped("total"))
    
                # Mantener el comportamiento actual para acumuladores anuales.
                if accumulator_type.period == "year" and not amount:
                    continue
    
                year = payslip.date_to.year
                month = payslip.date_to.month
    
                if accumulator_type.period == "year":
                    accumulator_year = year
                else:
                    accumulator_year = 0
    
                accumulator = Accumulator.search([
                    ("employee_id", "=", payslip.employee_id.id),
                    ("accumulator_type_id", "=", accumulator_type.id),
                    ("year", "=", accumulator_year),
                ], limit=1)
    
                # Crear el acumulador si todavía no existe.
                if not accumulator:
                    accumulator = Accumulator.create({
                        "employee_id": payslip.employee_id.id,
                        "accumulator_type_id": accumulator_type.id,
                        "year": accumulator_year,
                        "stored_amount": 0.0,
                        "company_id": payslip.company_id.id,
                    })
    
                # Comprobar si este recibo ya fue procesado.
                existing_line = AccumulatorLine.search([
                    ("accumulator_id", "=", accumulator.id),
                    ("payslip_id", "=", payslip.id),
                ], limit=1)
    
                if existing_line:
                    continue
    
                # Registrar el historial.
                AccumulatorLine.create({
                    "accumulator_id": accumulator.id,
                    "payslip_id": payslip.id,
                    "year": year,
                    "month": month,
                    "amount": amount,
                })
    
                # Solamente los acumuladores anuales almacenan
                # el importe directamente.
                if accumulator_type.period == "year":
                    accumulator.stored_amount += amount