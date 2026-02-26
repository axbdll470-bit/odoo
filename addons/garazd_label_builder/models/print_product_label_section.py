# Copyright © 2023 Garazd Creation (https://garazd.biz)
# @author: Yurii Razumovskyi (support@garazd.biz)
# @author: Iryna Razumovska (support@garazd.biz)
# License OPL-1 (https://www.odoo.com/documentation/15.0/legal/licenses.html).

import base64
import requests
from typing import Dict
from werkzeug.urls import url_encode

from odoo import _, _lt, api, fields, models, modules
from odoo.exceptions import ValidationError
from odoo.tools.float_utils import float_compare


class PrintProductLabelSection(models.Model):
    _name = "print.product.label.section"
    _description = 'Template Sections of Product Labels'
    _order = 'sequence'

    @api.model
    def _get_installed_languages(self):
        langs = self.env['res.lang'].with_context(active_test=True).search([])
        return "[('id', 'in', %s)]" % langs.ids

    def _default_sequence(self):
        return (self.search([], order="sequence desc", limit=1).sequence or 0) + 1

    @api.model
    def default_get(self, fields_list):
        default_vals = super(PrintProductLabelSection, self).default_get(fields_list)
        test_mode = modules.module.current_test
        if not test_mode:
            default_vals['preview_overlay'] = self.env.user.print_label_preview_overlay
        return default_vals

    sequence = fields.Integer(default=_default_sequence)
    template_id = fields.Many2one(
        comodel_name='print.product.label.template',
        string='Template',
        ondelete='cascade',
        required=True,
    )
    template_preview_html = fields.Html(compute='_compute_template_preview_html')
    preview = fields.Boolean(default=True, help='Show the sample label.')
    preview_overlay = fields.Boolean(
        compute='_compute_preview_overlay',
        inverse='_inverse_preview_overlay',
        help='Highlight the section area and show section boundaries.',
    )
    type = fields.Selection(
        selection=[
            ('text', 'Text'),
            ('field', 'Model Field'),
            ('price', 'Price'),
            ('promo_price', 'Promo Price'),
            ('image', 'Image'),
            ('special', 'Special'),
        ],
        default='text',
        required=True,
        ondelete={
            # NOTE: These types are moved to the special_type field. This scripts should migrate them properly.
            'multi_price': lambda recs: recs.write({'type': 'special', 'special_type': 'multi_price'}),
            'product_attributes': lambda recs: recs.write({'type': 'special', 'special_type': 'product_attributes'}),
        },
    )
    special_type = fields.Selection(
        selection=[
            ('current_date', 'Current Date'),
        ],
    )

    value = fields.Char(translate=True)
    value_format = fields.Char(string='Format', help='Format for date and digit fields.')
    value_use_local_format = fields.Boolean(
        string='Number Localization',
        help='This option must be activated if you need a local number format, that includes the language '
             'parameters "Decimal" and "Thousands Separator" and others. For instance, "1000.00" -> "1.000,00". '
             'If the section language is set, this language is used in priority.',
    )
    value_prefix = fields.Char()
    value_suffix = fields.Char()
    value_is_uppercase = fields.Boolean(string='Uppercase')
    value_is_capitalized = fields.Boolean(string='Capitalize')

    image = fields.Binary(attachment=True)

    field_id = fields.Many2one(
        comodel_name='ir.model.fields',
        string='Field',
        ondelete='set null',
        domain="[('id', 'in', field_ids)]",
        context={'hide_model': True},
    )
    field_name = fields.Char(related='field_id.name')
    field_ids = fields.Many2many(
        comodel_name='ir.model.fields',
        string='Available Fields',
        help='Technical field for a domain',
        compute='_compute_field_ids',
    )
    field_ttype = fields.Selection(related='field_id.ttype')
    relation_model_id = fields.Many2one(
        comodel_name='ir.model',
        compute='_compute_relation_model_id',
    )
    relation_field_id = fields.Many2one(
        comodel_name='ir.model.fields',
        help='The first level of the relation field. Allow you to select related fields'
             ' in case when you have chosen the "Field" with the type "many2one".',
        context={'hide_model': True},
    )
    relation_field_ttype = fields.Selection(related='relation_field_id.ttype', string="Relation Field Type")
    relation_field_domain = fields.Binary(
        compute='_compute_relation_field_domain',
        help='Technical field for the dynamic domain.',
    )
    height = fields.Float(string='Height, mm', default=5, digits=(10, 2), help='Section Height in mm.')
    width = fields.Float(digits=(10, 2), help='Section Width.')
    width_measure = fields.Selection(selection=[('%', 'Percents'), ('mm', 'mm')], default='%', required=True)
    position = fields.Selection(
        selection=[
            ('none', 'Full Width'),
            ('left', 'Left Side'),
            ('right', 'Right Side'),
        ],
        string='Float',
        default='none',
        required=True,
    )
    line_height = fields.Float(digits=(10, 2), default=1.0, help='Section Line Height Ratio.')
    align = fields.Selection(
        selection=[
            ('left', 'Left'),
            ('center', 'Center'),
            ('right', 'Right'),
            ('justify', 'Justify'),
        ],
        default='center',
        required=True,
    )
    font_size = fields.Float(digits=(10, 2), default=12, required=True)
    font_size_measure = fields.Selection(
        selection=[('px', 'Pixels'), ('mm', 'mm')],
        string='Measure',
        default='px',
        required=True,
    )
    font_weight = fields.Selection(
        selection=[
            ('100', '100'),
            ('normal', 'normal'),
            ('bold', 'bold'),
            ('900', '900'),
        ],
        default='normal',
        required=True,
    )
    letter_spacing = fields.Float(digits=(10, 2), help='Space between letters, in mm.')
    text_decoration = fields.Selection(
        selection=[
            ('line-through', 'Line Through'),
            ('none', 'None'),
        ],
        default='none',
    )
    text_color = fields.Char(default='#000000')
    widget = fields.Selection(
        selection=[
            ('barcode', 'Barcode'),
            ('qr_code', 'QR code'),
            ('image', 'Image'),
        ],
    )
    barcode_is_humanreadable = fields.Boolean(string='Human-readable')
    barcode_symbology = fields.Selection(
        selection=[
            ('auto', 'Auto'),
            ('EAN8', 'EAN8'),
            ('EAN13', 'EAN13'),
            ('Code128', 'Code128'),
        ],
        string='Symbology',
        default='auto',
        required=True,
    )
    make_url_absolute = fields.Boolean(
        string='Absolute URL',
        help="If the section value is a URL, and it's a relative, you can make it "
             "absolute and add your base domain by activating this option.",
    )
    currency_position = fields.Selection(
        selection=[
            ('default', 'By default'),
            ('before', 'Before price'),
            ('after', 'After price'),
            ('none', 'Without currency code'),
        ],
        default='default',
        required=True,
    )

    # HTML params
    padding_top = fields.Float(digits=(10, 2), help='Page Top Padding, in mm.')
    padding_bottom = fields.Float(digits=(10, 2), help='Page Bottom Padding, in mm.')
    padding_left = fields.Float(digits=(10, 2), help='Page Left Padding, in mm.')
    padding_right = fields.Float(digits=(10, 2), help='Page Right Padding, in mm.')
    margin_top = fields.Float(digits=(10, 2), help='Page Top Margin, in mm.')
    margin_bottom = fields.Float(digits=(10, 2), help='Page Bottom Margin, in mm.')
    margin_left = fields.Float(digits=(10, 2), help='Page Left Margin, in mm.')
    margin_right = fields.Float(digits=(10, 2), help='Page Right Margin, in mm.')
    with_border_top = fields.Boolean(string="Border Top")
    with_border_bottom = fields.Boolean(string="Border Bottom")
    with_border_left = fields.Boolean(string="Border Left")
    with_border_right = fields.Boolean(string="Border Right")
    border_width = fields.Integer(default=1, help='Border Width, in px')
    with_background = fields.Boolean(string="Background")
    background_color = fields.Char(default='#BBBBBB')

    # Preview options
    zoom_to_fit = fields.Boolean(default=True)

    # Other
    language_id = fields.Many2one(
        comodel_name='res.lang',
        domain=lambda self: self._get_installed_languages(),
        help="The language that will be forced to translate the value of this section.",
    )
    parent_id = fields.Many2one(comodel_name='print.product.label.section')
    active = fields.Boolean(default=True)

    @api.constrains('height')
    def _check_height(self):
        for section in self:
            if not section.height:
                raise ValidationError(_('The section height must be set.'))

    @api.constrains('type', 'widget', 'field_id', 'relation_field_id')
    def _check_widget(self):
        for section in self:
            if section.widget == 'image' and section.type != 'field':
                raise ValidationError(_('You can use the "Image" widget only for the "Model Fields" section types.'))

    @api.depends('type')
    def _compute_field_ids(self):
        for section in self:
            if section.type == 'field':
                domain = [
                    ('model', '=', 'print.product.label.line'),
                    # exclude technical fields
                    ('name', 'not in', [
                        'id', 'sequence', 'wizard_id', 'write_date', 'write_uid',
                        'create_uid', 'create_date', 'display_name', 'qty', 'qty_initial',
                    ]),
                ] + self._get_field_domain()
                available_fields = self.env['ir.model.fields'].search(domain)
                section.field_ids = [(6, 0, available_fields.ids)]
            else:
                section.field_ids = None

    @api.depends('type', 'field_id')
    def _compute_relation_model_id(self):
        for section in self:
            if section.type == 'field' and section.field_id.ttype in self.relation_field_types():
                section.relation_model_id = self.env['ir.model'].search([
                    ('model', '=', section.field_id.relation)
                ])[:1].id
            else:
                section.relation_model_id = None

    @api.depends('type', 'field_id', 'relation_field_id')
    def _compute_relation_field_domain(self):
        for section in self:
            section.relation_field_domain = [
                ('model_id', '=', section.relation_model_id.id),
                # flake8: noqa: E501
                ('ttype', 'in', self.non_relation_field_types()),
            ]

    @api.depends('template_id')
    def _compute_template_preview_html(self):
        for section in self:
            # flake8: noqa: E501
            section.template_preview_html = section.template_id.with_context(
                editable_section_id=section.id,
                zoom_to_fit=section.zoom_to_fit
            ).preview_html

    @api.depends_context('uid')
    def _compute_preview_overlay(self):
        for section in self:
            section.preview_overlay = self.env.user.print_label_preview_overlay

    def _inverse_preview_overlay(self):
        for section in self:
            self.env.user.sudo().print_label_preview_overlay = section.preview_overlay

    @api.onchange('type', 'field_id', 'widget')
    def _onchange_widget(self):
        for section in self:
            # flake8: noqa: E501
            # Reset the "Price" widget
            if section.widget == 'price' and section.field_id != self.env.ref('garazd_label_builder.field_print_product_label_line__price'):
                section.widget = False
            # Reset the value format
            section.value_format = False

    @api.model
    def binary_field_types(self):
        return ['binary']

    @api.model
    def text_field_types(self):
        return ['char', 'text', 'html', 'selection']

    @api.model
    def digit_field_types(self):
        return ['float', 'monetary', 'integer']

    @api.model
    def date_field_types(self):
        return ['date', 'datetime']

    @api.model
    def relation_field_types(self):
        return ['many2one']

    @api.model
    def multi_relation_field_types(self):
        return ['many2many', 'one2many']

    @api.model
    def allowed_text_field_types(self):
        return self.text_field_types() + self.digit_field_types() + self.date_field_types()

    @api.model
    def non_relation_field_types(self):
        return self.binary_field_types() + self.text_field_types() + self.digit_field_types() + self.date_field_types()

    @api.model
    def all_relation_field_types(self):
        return self.relation_field_types() + self.multi_relation_field_types()

    @api.model
    def _get_field_domain(self):
        return [('ttype', 'in', self.non_relation_field_types() + self.relation_field_types())]

    def get_float_position(self):
        self.ensure_one()
        width = 100 if self.width_measure == '%' and self.width > 100 else self.width
        return "width: %(width).2f%(measure)s; float: %(float)s;" % {
            'width': width,
            'measure': self.width_measure,
            'float': self.position,
        }

    def get_barcode_size(self, barcode_type: str=None) -> Dict[str, int]:
        self.ensure_one()
        # flake8: noqa: E501
        multiplier = int(self.env['ir.config_parameter'].sudo().get_param('garazd_product_label.barcode_multiplier', 1))
        barcode_size = {'width': 600 * multiplier, 'height': 100 * multiplier}
        if barcode_type == 'QR':
            barcode_size['width'] = barcode_size['height'] = int(self.height * 40)
        return barcode_size

    def get_border_style(self):
        self.ensure_one()
        border_style = ''
        for side in ['top', 'bottom', 'left', 'right']:
            if self['with_border_%s' % side]:
                border_style += 'border-%(side)s: %(width)dpx solid #000; ' % {
                    'side': side,
                    'width': self.border_width,
                }
        return border_style

    def get_background_style(self):
        self.ensure_one()
        bg_style = ''
        if self.with_background and self.background_color:
            bg_style += f'background-color: {self.background_color}; '
        return bg_style

    def get_html_style(self, label=None) -> str:
        self.ensure_one()
        style = "overflow: hidden; " \
                "height: %(height).2fmm; " \
                "padding: %(padding_top).2fmm %(padding_right).2fmm" \
                " %(padding_bottom).2fmm %(padding_left).2fmm; " \
                "margin: %(margin_top).2fmm %(margin_right).2fmm" \
                " %(margin_bottom).2fmm %(margin_left).2fmm; " \
                "text-align: %(align)s; " \
                "font-size: %(font_size)s; " \
                "color: %(text_color)s; " \
                "line-height: %(line_height).2f; " \
                "letter-spacing: %(letter_spacing).2fmm; " \
                "font-weight: %(font_weight)s; "\
                "text-decoration: %(text_decoration)s;" % {
                    'height': self.height,
                    'align': self.align,
                    'font_size': '%.2f%s' % (self.font_size, self.font_size_measure),
                    'text_color': self.text_color,
                    'line_height': self.line_height,
                    'letter_spacing': self.letter_spacing,
                    'font_weight': self.font_weight,
                    'padding_top': self.padding_top,
                    'padding_right': self.padding_right,
                    'padding_bottom': self.padding_bottom,
                    'padding_left': self.padding_left,
                    'margin_top': self.margin_top,
                    'margin_right': self.margin_right,
                    'margin_bottom': self.margin_bottom,
                    'margin_left': self.margin_left,
                    'text_decoration': self.text_decoration or 'none',
                }
        # Section width settings
        style += "clear: both;" if self.position == 'none' else self.get_float_position()
        # Section borders
        style += self.get_border_style()
        # Section background
        style += self.get_background_style()
        # Hide the crossed regular price section if a price and the promo price are equal
        # pylint: disable-msg=too-many-boolean-expressions
        if ((self.type == 'price' or self.type == 'field' and self.field_name == 'price')
                and 'promo_price' in self.template_id.section_ids.mapped('type')
                and label and float_compare(label.price, label.promo_price, precision_digits=2) == 0
        ):
            style += "opacity: 0;"
        return style

    def _format_digit_value(self, value) -> str:
        self.ensure_one()
        try:
            if self.value_use_local_format:
                lang = self.language_id or self.env['res.lang'].search([
                    ('code', '=', self.env.context.get('lang') or self.env.user.lang)
                ])
                digit_value = lang.format(self.value_format or '%.2f', value, grouping=True)
            else:
                digit_value = ('%s' % (self.value_format or '%s')) % value
        except (ValueError, TypeError):
            digit_value = 'ERROR! Check the format'
        return digit_value

    def _format_date_value(self, value) -> str:
        """
        Format the date and datime values.
        :param value: datetime
        """
        self.ensure_one()
        lang = self.env['res.lang']._lang_get(self.env.lang) or self.env.ref('base.lang_en')
        return value.strftime(self.value_format or lang.date_format)

    def _get_field_value(self, record, field) -> str:
        """Return a value of the "field" for the "record"."""
        self.ensure_one()
        section = self

        # Force using a language specified in this section
        if section.language_id:
            record = record.with_context(lang=section.language_id.code)

        # Retrieving a value
        if field.ttype == 'selection':
            selection = record.fields_get([field.name])[field.name].get('selection', [])
            vals = dict(selection)
            value = vals.get(record[field.name])
        else:
            value = record[field.name]

        # Format empty values
        value = value if value is not False else ''

        # Format values for the digit and date fields
        if value and not section.widget:

            # Format values for the digit fields
            if field.ttype in self.digit_field_types():
                value = section._format_digit_value(value)

            # Format values for the date fields
            elif field.ttype in ['date', 'datetime']:
                value = fields.Datetime.context_timestamp(self.with_context(tz=self.env.user.tz), value)
                value = section._format_date_value(value)

        return value

    @api.model
    def process_price_value(self, label, price: float, currency=None) -> float:
        """
        Post-processing of the price value before converting to the string.
        Method to override.
        """
        self.ensure_one()
        return price

    def _get_price_value(self, label, pricelist=False, min_quantity=1.0) -> str:
        self.ensure_one()
        section = self
        product = label.product_id
        if pricelist:
            price = pricelist._get_product_price(product, min_quantity)
        else:
            price = label.price
        currency = pricelist.currency_id if pricelist else label.currency_id

        # Post-processing before converting to the string
        value = self.process_price_value(label, price, currency=currency)

        # Converting to the string
        value = section._format_digit_value(value)

        if section.currency_position != 'none':
            # flake8: noqa: E501
            before = section.currency_position == 'before' or section.currency_position == 'default' and currency.position == 'before'
            if before:
                value = '%s %s' % (currency.symbol, value)
            else:
                value = '%s %s' % (value, currency.symbol)
        return value

    def _get_special_type_value(self, label):
        self.ensure_one()
        section = self
        value = ''

        if section.special_type == 'current_date':
            value = section._format_date_value(fields.Datetime.context_timestamp(self, fields.Datetime.now()))

        return value

    def _get_html_value(self, recordset):
        """ Method to override. """
        self.ensure_one()

    def _get_relation_field_value(self, record):
        self.ensure_one()
        section = self
        value = ''

        if record:
            # Many2one -> Text and digit fields
            if section.relation_field_ttype in self.allowed_text_field_types():
                value = section._get_field_value(record, section.relation_field_id)

        return value

    def _get_value(self, label):
        self.ensure_one()
        section = self
        value = ''

        if section.type == 'text':
            value = section.value or ''

        elif section.type == 'price':
            value = section._get_price_value(label, label.wizard_id.pricelist_id)

        elif section.type == 'promo_price' and label.wizard_id.sale_pricelist_id:
            value = section._get_price_value(label, label.wizard_id.sale_pricelist_id)

        elif section.type == 'special' and section.special_type:
            value = section._get_special_type_value(label)

        elif section.type == 'field' and section.field_id:

            # Text and digit fields
            if section.field_ttype in self.allowed_text_field_types():
                value = section._get_field_value(label, section.field_id)

            # Many2one/Many2many/One2many fields - Implemented in the Pro version of the Label Builder
            elif section.field_ttype in self.all_relation_field_types() and not section.relation_field_id:
                value = section._get_html_value(label[section.field_id.name])

            elif section.relation_field_id and section.field_id.ttype in self.all_relation_field_types():
                record = label[section.field_id.name]
                value = section._get_relation_field_value(record)

        return value

    def _postprocess_value(self, value: str) -> str:
        self.ensure_one()
        section = self

        if not value:
            return ''

        # Prefix and Suffix
        if section.value_prefix:
            value = f"{section.value_prefix}{value}"
        if section.value_suffix:
            value = f"{value}{section.value_suffix}"

        if section.value_is_capitalized:
            value = value.capitalize()
        if section.value_is_uppercase:
            value = value.upper()

        # Make a URL an absolute, if it's relative
        if value and section.make_url_absolute and not value.startswith('http'):
            value = f"{section.get_base_url().rstrip('/')}{value}"

        return value

    def get_value(self, label) -> str:
        """Return value for a section depending on label.
        :param label: record of "print.product.label.line" model
        :return: str
        """
        self.ensure_one()
        section_sudo = self.sudo()  # Add sudo to allow users without "Administration/Access Rights" generate labels

        # Force using a language specified in this section
        if section_sudo.language_id:
            section_sudo = section_sudo.with_context(lang=section_sudo.language_id.code)

        value = section_sudo._get_value(label)
        value = section_sudo._postprocess_value(value)
        return value

    def _get_record_model_field(self, label) -> tuple:
        self.ensure_one()
        section = self.sudo()  # Add sudo to allow users without "Administration/Access Rights" generate labels

        if section.type == 'image':
            if not section.image:
                return None, None, None
            return self._name, 'image', self

        if section.type != 'field' or section.relation_field_ttype != 'many2one' and (
                not section.relation_model_id
                or not section.relation_field_id or section.relation_field_id.ttype != 'binary'
        ):
            return None, None, None

        model_name = section.relation_model_id.model
        relation_field_name = section.relation_field_id.name
        record = label[section.field_id.name]

        return model_name, relation_field_name, record

    @api.model
    def _get_image_url(self, model_name: str, record_id: int, field_name: str, as_data_uri: bool=False) -> str:
        res = ''
        record = self.env[model_name].browse(record_id)
        if record:
            if as_data_uri:
                datas = record[field_name]
                if datas:
                    res = self.env['ir.qweb'].with_context(webp_as_jpg=True)._get_converted_image_data_uri(datas)
            else:
                res = '/web/image/%s/%d/%s' % (model_name, record_id, field_name)
        return res

    def get_image_url(self, label, as_data_uri: bool=False) -> str:
        """
        Return URL for a section binary field depending on label.
        :param as_data_uri: indicate should return data string instead of a URL
        :param label: record of "print.product.label.line" model
        :return: str
        """
        self.ensure_one()
        model_name, relation_field_name, record = self._get_record_model_field(label)
        return self._get_image_url(model_name, record.id, relation_field_name, as_data_uri)

    def get_barcode_image(self, barcode_type: str, value: str):
        """
        Generate image and return it as data_uri.
        :param barcode_type: 'QR',
        """
        self.ensure_one()
        section = self
        data_uri = ''

        barcode_size = section.get_barcode_size(barcode_type)

        encoded_params = url_encode({
            'barcode_type': barcode_type,
            'value': value,
            'width': barcode_size['width'],
            'height': barcode_size['height'],
            'quiet': 0,
            'humanreadable': int(self.barcode_is_humanreadable),
        })
        barcode_url = f"{self.get_base_url().rstrip('/')}/report/barcode/?{encoded_params}"
        response = requests.get(barcode_url)
        datas = response.content
        if datas:
            data_uri = 'data:image/png;base64, %s' % base64.b64encode(datas).decode("utf-8")
        return data_uri

    @api.depends(
        'type', 'value', 'field_id', 'field_id.field_description', 'relation_field_id',
        'relation_field_id.field_description', 'widget', 'special_type',
    )
    def _compute_display_name(self):
        for section in self:
            name = "%s%s" % (
                section.type == 'text' and (section.value and f"{_lt('Text:')} {section.value}" or _lt('Blank'))
                or section.type == 'field' and "%s %s" % (
                    section.field_id.field_description,
                    section.relation_field_id and section.relation_field_id.field_description or '',
                )
                or section.type == 'price' and _lt('Price')
                or section.type == 'promo_price' and _lt('Promo Price')
                or section.type == 'special' and section.special_type == 'current_date' and _lt('Current Date')
                or section.type == 'image' and _lt('Image'),
                section.widget and (" (widget: %s)" % section.widget) or '',
            )
            section.display_name = name

    def action_pdf_preview(self):
        self.ensure_one()
        return self.template_id.action_pdf_preview()

    def action_edit(self):
        self.ensure_one()
        return {
            'name': self.display_name,
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'print.product.label.section',
            'res_id': self.id,
        }

    def action_move_up(self):
        self.ensure_one()
        self.sequence -= 1

    def action_move_down(self):
        self.ensure_one()
        self.sequence += 1
