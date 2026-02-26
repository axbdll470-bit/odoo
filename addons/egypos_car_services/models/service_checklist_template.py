# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _


class ServiceChecklistCategory(models.Model):
    _name = 'service.checklist.category'
    _description = 'Service Checklist Category'
    _order = 'name'

    name = fields.Char(string='Category Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)
    active = fields.Boolean(string='Active', default=True)


class ServiceChecklistTemplate(models.Model):
    _name = 'service.checklist.template'
    _description = 'Service Checklist Template'
    _order = 'name'

    name = fields.Char(string='Template Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)
    active = fields.Boolean(string='Active', default=True)
    line_ids = fields.One2many('service.checklist.template.line', 'template_id', string='Checklist Items')

    def action_duplicate(self):
        """Duplicate template"""
        self.ensure_one()
        copy = self.copy({'name': _('%s (Copy)') % self.name})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'service.checklist.template',
            'res_id': copy.id,
            'view_mode': 'form',
            'target': 'current',
        }


class ServiceChecklistTemplateLine(models.Model):
    _name = 'service.checklist.template.line'
    _description = 'Service Checklist Template Line'
    _order = 'sequence, id'

    sequence = fields.Integer(string='Sequence', default=10)
    template_id = fields.Many2one('service.checklist.template', string='Template', required=True, ondelete='cascade')
    name = fields.Char(string='Check Item', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)
    category_id = fields.Many2one('service.checklist.category', string='Category', ondelete='set null')
