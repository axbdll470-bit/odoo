from odoo import models, fields, api
from datetime import date

class DailyReportWizard(models.TransientModel):
    _name = 'daily.report.wizard'
    _description = 'Daily Report Wizard'

    date = fields.Date(string='Date', required=True, default=fields.Date.context_today)
    company_id = fields.Many2one('res.company', string='Company', required=True, default=lambda self: self.env.company)

    def action_print_report(self):
        data = {
            'date': self.date,
            'company_id': self.company_id.id,
        }
        return self.env.ref('egypos_car_services.action_report_daily').report_action(self, data=data)
