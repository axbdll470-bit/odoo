# -*- coding: utf-8 -*-
# Part of EgyPOS. See LICENSE file for full copyright and licensing details.

import base64
import io
import logging
import os
import re
import unicodedata

from odoo import models, fields, api
from odoo.modules.module import get_module_path
from odoo.osv import expression
from odoo.tools.translate import _
from odoo.exceptions import ValidationError
from datetime import datetime, date

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover - Pillow is an optional dependency in some envs
    Image = ImageDraw = ImageFont = None


_logger = logging.getLogger(__name__)


HEX_COLOR_PATTERN = re.compile(r'^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$')
COLOR_NAME_TO_HEX = {
    # Core palette
    'white': '#ffffff',
    'black': '#000000',
    'silver': '#c0c0c0',
    'gray': '#808080',
    'blue': '#1e90ff',
    'red': '#dc143c',
    'brown': '#8b4513',
    'gold': '#ffd700',
    'green': '#228b22',
    'beige': '#f5f5dc',
    'cream': '#fffdd0',
    'navy': '#001f3f',
    # Extended whites / silvers / grays
    'pearl white': '#f6f4f0',
    'ivory snow': '#fdf5e6',
    'glacier white': '#eef4fb',
    'satin silver': '#d6dbe0',
    'gunmetal grey': '#555c66',
    'magnetic gray': '#4f5358',
    'graphite': '#3f4246',
    'charcoal mist': '#2b2d30',
    'midnight black': '#121214',
    'obsidian': '#1a1a1d',
    'jet black': '#0a0a0a',
    'phantom black': '#050505',
    'crystal black': '#111112',
    'shadow black': '#1b1b1e',
    'raven': '#1c1b22',
    'steel black': '#2a2a2f',
    'arctic white': '#f9fbff',
    'polar silver': '#e2e8ee',
    'mercury gray': '#979ca3',
    'shadow gray': '#6e7178',
    'cement gray': '#7d7f83',
    'flint gray': '#5f6368',
    'frost grey': '#cfd6dc',
    'cloud gray': '#d9dce1',
    'lunar gray': '#b4b9c0',
    'pearl grey': '#c6c8cd',
    'slate stone': '#7a838d',
    # Blues / purples
    'storm blue': '#24364c',
    'midnight blue': '#14213d',
    'deep sea blue': '#0b3d91',
    'nautical blue': '#1f4f82',
    'electric blue': '#1b6ca8',
    'skyline blue': '#5ea3d1',
    'ice blue': '#c5e9ff',
    'slate blue': '#4d6a9a',
    'indigo night': '#1a2b5f',
    'royal purple': '#4c2b63',
    'amethyst': '#6f42c1',
    'plum': '#5e315b',
    'obsidian blue': '#001f54',
    'cobalt blue': '#0047ab',
    'sapphire': '#0f52ba',
    'pacific blue': '#1ca3ec',
    'cerulean': '#007ba7',
    'deep teal': '#014d4e',
    'pearl blue': '#91b8d4',
    'azure mist': '#cfe8ff',
    'denim blue': '#1d4e89',
    'regal blue': '#123c69',
    'harbor blue': '#2f6690',
    'baltic blue': '#1f456e',
    'lagoon blue': '#007ea7',
    'oceanic teal': '#066a75',
    'seaside teal': '#128a8a',
    'steel blue': '#4682b4',
    'pacific teal': '#20b2aa',
    # Greens
    'olive green': '#556b2f',
    'army green': '#4b5320',
    'forest green': '#0b6623',
    'emerald green': '#2ecc71',
    'lime green': '#a4c639',
    'mint green': '#b7efc5',
    'seafoam': '#bfe4d7',
    'teal': '#008080',
    'turquoise': '#40e0d0',
    'aqua blue': '#00bcd4',
    'petrol blue': '#004953',
    'verdant green': '#3f8a5d',
    'pistachio': '#c5e3bf',
    'pine green': '#0a4d3c',
    'hunter green': '#355e3b',
    'moss green': '#8a9a5b',
    'fern green': '#4f7942',
    'citron': '#9fa91f',
    # Reds / oranges / yellows
    'burgundy': '#800020',
    'maroon': '#6b1b1a',
    'crimson': '#b11226',
    'ruby red': '#9b111e',
    'candy apple red': '#d90429',
    'wine red': '#722f37',
    'rosso corsa': '#d40000',
    'sunset orange': '#f55c3d',
    'copper orange': '#b25f2e',
    'burnt orange': '#c04e24',
    'terracotta': '#b04a2e',
    'mahogany': '#4a2511',
    'cinnamon': '#a0522d',
    'clay': '#b76e79',
    'sahara gold': '#c6913e',
    'bronze': '#b08d57',
    'champagne': '#e6d3b1',
    'desert sand': '#d9c3a3',
    'khaki': '#c3b091',
    'sunshine yellow': '#ffe14d',
    'canary yellow': '#ffd300',
    'mustard yellow': '#dcae1d',
    'solar flare': '#ff9636',
    'coral': '#ff6f61',
    'amber': '#ffbf00',
    'butterscotch': '#eda85b',
    'apricot': '#f7b267',
    # Pinks / purples
    'rose gold': '#e0a899',
    'blush pink': '#f7c6c7',
    'cherry blossom': '#ffb7c5',
    'flamingo pink': '#fc8eac',
    'dusty rose': '#caa0a0',
    'mulberry': '#70193d',
    'magenta': '#d81b60',
    'lavender mist': '#c3aed6',
    'lilac': '#b497bd',
    'snow drift': '#f7fbff',
    # Browns / earth tones
    'mocha': '#876551',
    'espresso': '#36241d',
    'chestnut': '#7b3f00',
    'walnut': '#5b3a29',
    'maple brown': '#c47d3c',
    'sandstone': '#c2a083',
    'mojave sand': '#b49774',
    'stone beige': '#d0c0aa',
    # General CSS fallbacks
    'pink': '#ffc0cb',
    'purple': '#800080',
    'orange': '#ffa500',
    'yellow': '#ffff00',
    'cyan': '#00ffff',
    'violet': '#8a2be2',
    'indigo': '#4b0082',
}


class WorkshopVehicleFuelType(models.Model):
    _name = 'workshop.vehicle.fuel.type'
    _description = 'Vehicle Fuel Type'
    _order = 'name'

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, help='Unique identifier used in filters and default data.')
    description = fields.Text()
    active = fields.Boolean(default=True)

    @api.constrains('code')
    def _check_code_unique(self):
        for record in self:
            if record.code:
                existing = self.search([
                    ('code', '=', record.code),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError('Fuel type code must be unique.')


class WorkshopVehicleTransmission(models.Model):
    _name = 'workshop.vehicle.transmission'
    _description = 'Vehicle Transmission Type'
    _order = 'name'

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, help='Unique identifier used in filters and default data.')
    description = fields.Text()
    active = fields.Boolean(default=True)

    @api.constrains('code')
    def _check_code_unique(self):
        for record in self:
            if record.code:
                existing = self.search([
                    ('code', '=', record.code),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError('Transmission code must be unique.')


class WorkshopVehicle(models.Model):
    _name = 'workshop.vehicle'
    _description = 'Workshop Vehicle'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'plate_number'

    ARABIC_LETTER_MAP = {
        'ا': 'A', 'ب': 'B', 'ح': 'J', 'د': 'D', 'ر': 'R',
        'س': 'S', 'ص': 'X', 'ط': 'T', 'ع': 'E', 'ق': 'G',
        'ك': 'K', 'ل': 'L', 'م': 'Z', 'ن': 'N', 'هـ': 'H',
        'ه': 'H', 'و': 'U', 'ى': 'V', 'ي': 'V',
    }
    ARABIC_DIGIT_MAP = {
        '٠': '0', '١': '1', '٢': '2', '٣': '3', '٤': '4',
        '٥': '5', '٦': '6', '٧': '7', '٨': '8', '٩': '9',
    }
    LATIN_DIGIT_MAP = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
    # Only these specific Arabic letters are allowed in Saudi plates
    # Note: ي (YEH) is accepted but auto-converted to ى (ALEF MAKSURA)
    ALLOWED_ARABIC_LETTERS = {'ا', 'ب', 'ح', 'د', 'ر', 'س', 'ص', 'ط', 'ع', 'ق', 'ك', 'ل', 'م', 'ن', 'هـ', 'ه', 'و', 'ى', 'ي'}
    ALLOWED_ARABIC_DIGITS = set(ARABIC_DIGIT_MAP.keys())
    MAIN_PLATE_BACKGROUND = '#FFFFFF'
    PLATE_COLOR_STRIP = {
        'white': '#FFFFFF',
        'yellow': '#F5D352',
        'blue': '#2175D9',
        'green': '#1E8A44',
        'silver': '#BFC3C7',
    }
    ARABIC_FONT_CANDIDATES = [
        '/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf',
        '/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    ]
    LATIN_FONT_CANDIDATES = [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf',
    ]

    # Basic Information
    name = fields.Char(string='Vehicle Name', compute='_compute_name', store=True, index=True)
    plate_type = fields.Selection([
        ('saudi', 'Saudi'),
        ('foreign', 'Non-Saudi'),
    ], string='Plate Type', required=True, default='saudi', tracking=True)
    plate_country_id = fields.Many2one(
        'res.country',
        string='Plate Country',
        tracking=True,
        help='Country that issued the plate (for non-Saudi plates).',
        domain=[('egypos_active', '=', True)],
    )
    plate_number = fields.Char(
        string='Plate Number',
        required=True,
        index=True,
        tracking=True,
        help='Saudi format (when Plate Type is Saudi): up to 3 Arabic letters (ا ب ح د ر س ص ط ع ق ك ل م ن هـ و ى) '
             'followed by up to 4 Arabic digits (٠-٩). For non-Saudi plates, enter the plate as shown.',
        search='_search_plate_number',
    )
    plate_color = fields.Selection([
        ('white', 'White'),
        ('yellow', 'Yellow'),
        ('blue', 'Blue'),
        ('green', 'Green'),
        ('silver', 'Silver'),
    ], string='Plate Color', required=False, tracking=True, default="white",
       help='Color of the license plate')
    plate_color_display = fields.Html(string='Color', compute='_compute_plate_color_display')
    plate_image = fields.Binary(
        string='Plate Preview',
        compute='_compute_plate_image',
        store=True,
        attachment=False,
        help='Auto-generated plate preview based on entered plate number and country.',
    )
    plate_number_search = fields.Char(
        string='Plate Number Search Token',
        index=True,
        compute='_compute_plate_number_search',
        store=True,
    )
    plate_number_english = fields.Char(
        string='English Plate Number',
        compute='_compute_plate_number_english',
        store=True,
        readonly=True,
        help='Plate number converted from Arabic to English characters',
    )
    chassis_number = fields.Char(string='Chassis Number / VIN', index=True, tracking=True,
                                  help='Vehicle Identification Number')

    # Brand & Model
    brand_id = fields.Many2one('workshop.vehicle.brand', string='Brand', required=True,
                               ondelete='restrict', index=True, tracking=True)
    model_id = fields.Many2one('workshop.vehicle.model', string='Model', required=True,
                               ondelete='restrict', index=True, tracking=True,
                               domain="[('brand_id', '=', brand_id)]")

    # Vehicle Details
    year = fields.Integer(string='Manufacturing Year', tracking=True,
                          help='Year the vehicle was manufactured')
    color = fields.Char(string='Color', tracking=True)
    color_hex = fields.Char(string='Color Hex', compute='_compute_color_hex', store=True)

    fuel_type_id = fields.Many2one(
        'workshop.vehicle.fuel.type',
        string='Fuel Type',
        tracking=True,
        index=True,
        help='Fuel type used by this vehicle. Maintain list under Configuration.',
        default=lambda self: self.env.ref('egypos_car_services.workshop_vehicle_fuel_type_gasoline', raise_if_not_found=False),
    )

    transmission_type_id = fields.Many2one(
        'workshop.vehicle.transmission',
        string='Transmission',
        tracking=True,
        help='Transmission type for this vehicle. Maintain list under Configuration.',
        default=lambda self: self.env.ref('egypos_car_services.workshop_vehicle_transmission_automatic', raise_if_not_found=False),
    )

    Filter_Number = fields.Char(string='Filter Number', tracking=True)
    oil_liter= fields.Char(string='Oil liter', tracking=True)
    cylinder= fields.Char(string='Cylinder', tracking=True)


    # Owner Information
    owner_id = fields.Many2one('res.partner', string='Owner', required=True,
                               ondelete='restrict', index=True, tracking=True,
                               help='Vehicle owner from customers/partners',
                               search='_search_owner_id',
                               context={'show_phone_in_name_search': True})
    owner_phone = fields.Char(string='Owner Phone', related='owner_id.phone', readonly=True)
    owner_email = fields.Char(string='Owner Email', related='owner_id.email', readonly=True)
    purchase_date = fields.Date(string='Purchase Date', tracking=True)

    # Odometer & Service Tracking
    odometer = fields.Float(string='Current Odometer (km)', tracking=True,
                            help='Last recorded odometer reading')
    next_oil_change_visit_km = fields.Float(
        string='Next Oil Change Visit (km)',
        tracking=True,
        help='Target odometer reading for the next oil change visit.',
    )
    odometer_unit = fields.Selection([
        ('kilometers', 'Kilometers'),
        ('miles', 'Miles'),
    ], string='Odometer Unit', default='kilometers', required=True)

    last_service_date = fields.Date(string='Last Service Date', compute='_compute_service_info', store=True)
    last_service_ago = fields.Char(string='Last Service (Time Ago)', compute='_compute_service_info', store=True)
    last_service_odometer = fields.Float(string='Last Service Odometer', compute='_compute_service_info', store=True)
    next_service_odometer = fields.Float(string='Next Service Due (km)', compute='_compute_next_service', store=True)
    service_due = fields.Boolean(string='Service Due', compute='_compute_next_service', store=True,
                                  help='Service is due based on odometer reading')

    # Service History
    service_ids = fields.One2many('car.service', 'vehicle_id', string='Service History')
    service_count = fields.Integer(string='Total Services', compute='_compute_service_count')

    # Documents & Attachments
    registration_document = fields.Binary(string='Registration Document', attachment=True)
    registration_filename = fields.Char(string='Registration Filename')
    insurance_document = fields.Binary(string='Insurance Document', attachment=True)
    insurance_filename = fields.Char(string='Insurance Filename')
    insurance_expiry = fields.Date(string='Insurance Expiry Date', tracking=True)

    # Photos
    image_1920 = fields.Binary(string='Vehicle Photo', attachment=True, max_width=1920, max_height=1920)
    image_128 = fields.Binary(string='Vehicle Photo (128x128)', related='image_1920', max_width=128, max_height=128, store=True)

    # Status & Notes
    state = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('sold', 'Sold'),
    ], string='Status', default='active', tracking=True, index=True)

    notes = fields.Text(string='Internal Notes', help='Notes visible only to workshop staff')
    customer_notes = fields.Text(string='Customer Notes', help='Notes visible to customer')

    # Currency for displaying costs
    currency_id = fields.Many2one('res.currency', string='Currency',
                                   default=lambda self: self.env.company.currency_id)

    @api.constrains('plate_number')
    def _check_plate_number_unique(self):
        for record in self:
            if record.plate_number and isinstance(record.plate_number, str):
                plate_type = record.plate_type or 'saudi'
                domain = [
                    ('plate_number', '=', record.plate_number),
                    ('id', '!=', record.id),
                    ('plate_type', '=', plate_type),
                ]
                if plate_type == 'foreign':
                    domain.append(('plate_country_id', '=', record.plate_country_id.id or False))
                existing = self.search(domain)
                if existing:
                    raise ValidationError('Plate number must be unique!')

    @api.constrains('chassis_number')
    def _check_chassis_number_unique(self):
        for record in self:
            if record.chassis_number:
                existing = self.search([
                    ('chassis_number', '=', record.chassis_number),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError('Chassis number must be unique!')

    @api.constrains('year')
    def _check_year_range(self):
        for record in self:
            if record.year and (record.year < 1900 or record.year > 2100):
                raise ValidationError('Invalid manufacturing year!')

    @api.depends('brand_id.name', 'model_id.name', 'plate_number')
    def _compute_name(self):
        for vehicle in self:
            if vehicle.brand_id and vehicle.model_id:
                vehicle.name = f"{vehicle.brand_id.name} {vehicle.model_id.name} ({vehicle.plate_number or 'No Plate'})"
            elif vehicle.plate_number:
                vehicle.name = vehicle.plate_number
            else:
                vehicle.name = 'New Vehicle'

    @api.depends('service_ids', 'service_ids.state')
    def _compute_service_count(self):
        for vehicle in self:
            vehicle.service_count = len(vehicle.service_ids.filtered(lambda s: s.state == 'done'))

    @api.depends('color')
    def _compute_color_hex(self):
        for vehicle in self:
            value = (vehicle.color or '').strip()
            if not value:
                vehicle.color_hex = False
                continue

            if HEX_COLOR_PATTERN.match(value):
                vehicle.color_hex = value.upper()
                continue

            vehicle.color_hex = COLOR_NAME_TO_HEX.get(value.lower())

    @api.depends('service_ids', 'service_ids.state', 'service_ids.service_date', 'service_ids.odometer_reading')
    def _compute_service_info(self):
        for vehicle in self:
            completed_services = vehicle.service_ids.filtered(lambda s: s.state == 'done').sorted('service_date', reverse=True)
            if completed_services:
                last_service = completed_services[0]
                vehicle.last_service_date = last_service.service_date
                vehicle.last_service_odometer = last_service.odometer_reading
                
                # Calculate time ago display
                if last_service.service_date:
                    days_ago = (date.today() - last_service.service_date).days
                    if days_ago == 0:
                        vehicle.last_service_ago = _('Today')
                    elif days_ago == 1:
                        vehicle.last_service_ago = _('Yesterday')
                    elif days_ago < 7:
                        vehicle.last_service_ago = _('%d days ago') % days_ago
                    elif days_ago < 30:
                        weeks = days_ago // 7
                        vehicle.last_service_ago = _('%d week%s ago') % (weeks, 's' if weeks > 1 else '')
                    elif days_ago < 365:
                        months = days_ago // 30
                        vehicle.last_service_ago = _('%d month%s ago') % (months, 's' if months > 1 else '')
                    else:
                        years = days_ago // 365
                        vehicle.last_service_ago = _('%d year%s ago') % (years, 's' if years > 1 else '')
                else:
                    vehicle.last_service_ago = False
            else:
                vehicle.last_service_date = False
                vehicle.last_service_odometer = 0.0
                vehicle.last_service_ago = False

    @api.depends('odometer', 'last_service_odometer')
    def _compute_next_service(self):
        """Calculate when next service is due based on maintenance rules"""
        for vehicle in self:
            # Default service interval (10,000 km)
            service_interval = 10000

            # Get the smallest interval from active maintenance rules
            rule = self.env['car.maintenance.rule'].search([
                ('active', '=', True),
            ], limit=1, order='km_interval')

            if rule:
                service_interval = rule.km_interval

            # Calculate next service odometer
            if vehicle.last_service_odometer:
                vehicle.next_service_odometer = vehicle.last_service_odometer + service_interval
            else:
                vehicle.next_service_odometer = service_interval

            # Check if service is due
            vehicle.service_due = vehicle.odometer >= vehicle.next_service_odometer if vehicle.odometer else False

    @api.onchange('plate_number')
    def _onchange_plate_number(self):
        """Validate plate number in real-time"""
        if self.plate_number:
            try:
                normalized = self._normalize_plate_number(self.plate_number, plate_type=self.plate_type)
                self.plate_number = normalized
            except ValidationError as e:
                return {'warning': {
                    'title': _('Invalid Plate Number'),
                    'message': str(e.args[0]) if e.args else _('Please enter a valid plate number.')
                }}

    @api.onchange('plate_type')
    def _onchange_plate_type(self):
        """Re-validate plate number when plate type changes."""
        if self.plate_type != 'foreign':
            self.plate_country_id = False
            if not self.plate_color:
                self.plate_color = 'white'
        else:
            self.plate_color = False
        if self.plate_number:
            try:
                self.plate_number = self._normalize_plate_number(self.plate_number, plate_type=self.plate_type)
            except ValidationError as e:
                return {'warning': {
                    'title': _('Invalid Plate Number'),
                    'message': str(e.args[0]) if e.args else _('Please enter a valid plate number.')
                }}

    @api.onchange('brand_id')
    def _onchange_brand_id(self):
        """Clear model when brand changes"""
        if self.brand_id:
            self.model_id = False
            return {'domain': {'model_id': [('brand_id', '=', self.brand_id.id)]}}
        else:
            return {'domain': {'model_id': []}}

    @api.model
    def _normalize_saudi_plate(self, plate_value, raise_if_invalid=True):
        """Normalize and validate Saudi plate numbers (≤3 Arabic letters + ≤4 Arabic digits)."""

        # Allowed Arabic characters
        allowed_arabic_letters = self.ALLOWED_ARABIC_LETTERS
        allowed_arabic_digits = self.ALLOWED_ARABIC_DIGITS

        def _fail(message):
            if raise_if_invalid:
                raise ValidationError(_(message))
            return False

        if not isinstance(plate_value, str):
            return _fail('Plate number must be provided as text.')

        raw_value = plate_value.strip()
        if not raw_value:
            return _fail('Plate number cannot be empty or only spaces.')

        # Normalize Western digits to Arabic-Indic digits for validation.
        raw_value = raw_value.translate(self.LATIN_DIGIT_MAP)

        # Convert ي (YEH) to ى (ALEF MAKSURA) automatically
        raw_value = raw_value.replace('ي', 'ى')

        # Remove spaces for validation
        sanitized = ''.join(ch for ch in raw_value if not ch.isspace())
        if not sanitized:
            return _fail('Plate number must contain letters and digits.')

        letters = []
        digits = []
        first_type = None
        last_type = None
        transitions = 0

        for ch in sanitized:
            # Check if it's an allowed Arabic letter
            if ch in allowed_arabic_letters:
                current_type = 'letter'
                letters.append(ch)
            # Check if it's an allowed Arabic digit
            elif ch in allowed_arabic_digits:
                current_type = 'digit'
                digits.append(ch)
            else:
                # Character not allowed
                return _fail(f'Invalid character "{ch}". Only Arabic letters (ا ب ح د ر س ص ط ع ق ك ل م ن هـ و ى) and Arabic digits (٠-٩) are allowed.')

            if first_type is None:
                first_type = current_type

            if last_type is None:
                last_type = current_type
            elif current_type != last_type:
                transitions += 1
                last_type = current_type

            if transitions > 1:
                return _fail('Saudi plate numbers must group letters and digits (e.g., ا ب ح ١٢٣٤).')

        if not letters:
            return _fail('Plate number must include at least one Arabic letter.')
        if not digits:
            return _fail('Plate number must include at least one Arabic digit.')
        if len(letters) > 3:
            return _fail('Plate letters cannot exceed 3 characters.')
        if len(digits) > 4:
            return _fail('Plate digits cannot exceed 4 characters.')

        letters_str = ' '.join(letters)
        digit_block = ''.join(digits)

        if first_type == 'digit':
            result = f"{digit_block} {letters_str}".strip()
        else:
            result = f"{letters_str} {digit_block}".strip()

        return result

    @api.model
    def _normalize_foreign_plate(self, plate_value, raise_if_invalid=True):
        """Normalize and validate non-Saudi plate numbers."""
        def _fail(message):
            if raise_if_invalid:
                raise ValidationError(_(message))
            return False

        if not isinstance(plate_value, str):
            return _fail('Plate number must be provided as text.')

        raw_value = plate_value.strip()
        if not raw_value:
            return _fail('Plate number cannot be empty or only spaces.')
        if not any(ch.isalnum() for ch in raw_value):
            return _fail('Plate number must include at least one letter or digit.')

        normalized = re.sub(r'\s+', ' ', raw_value)
        normalized = self._split_arabic_letters(normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        return normalized.upper()

    @api.model
    def _split_arabic_letters(self, value):
        if not value:
            return value

        output = []
        prev_was_arabic_letter = False
        for ch in value:
            if ch.isspace():
                output.append(' ')
                prev_was_arabic_letter = False
                continue
            if self._is_arabic_letter(ch):
                if output and output[-1] != ' ' and prev_was_arabic_letter:
                    output.append(' ')
                output.append(ch)
                prev_was_arabic_letter = True
            else:
                output.append(ch)
                prev_was_arabic_letter = False
        return ''.join(output)

    @api.model
    def _is_arabic_letter(self, ch):
        try:
            name = unicodedata.name(ch)
        except ValueError:
            return False
        if 'ARABIC' not in name:
            return False
        return unicodedata.category(ch).startswith('L')

    @api.model
    def _normalize_plate_number(self, plate_value, plate_type='saudi', raise_if_invalid=True):
        plate_type = plate_type or 'saudi'
        if plate_type == 'saudi':
            return self._normalize_saudi_plate(plate_value, raise_if_invalid=raise_if_invalid)
        return self._normalize_foreign_plate(plate_value, raise_if_invalid=raise_if_invalid)

    def _prepare_plate_search_token(self, plate_value):
        if not plate_value:
            return False
        # Handle case where plate_value might not be a string
        if not isinstance(plate_value, str):
            plate_value = str(plate_value)
        return ''.join(ch for ch in plate_value.upper() if ch.isalnum())

    @api.depends('plate_number', 'plate_type')
    def _compute_plate_number_search(self):
        for vehicle in self:
            plate_value = vehicle.plate_number
            if plate_value:
                normalized = vehicle._normalize_plate_number(
                    plate_value,
                    plate_type=vehicle.plate_type,
                    raise_if_invalid=False,
                )
                plate_value = normalized or plate_value
            vehicle.plate_number_search = self._prepare_plate_search_token(plate_value)

    @api.depends('plate_color')
    def _compute_plate_color_display(self):
        """Show colored circle indicator"""
        color_map = {
            'white': '#FFFFFF',
            'yellow': '#FFD700',
            'blue': '#0066CC',
            'green': '#28A745',
            'silver': '#C0C0C0',
        }
        for vehicle in self:
            if vehicle.plate_color:
                color_hex = color_map.get(vehicle.plate_color, '#CCCCCC')
                border_color = '#000000' if vehicle.plate_color == 'white' else color_hex
                vehicle.plate_color_display = f'''
                    <span style="display: inline-flex; align-items: center;">
                        <span style="display: inline-block; width: 20px; height: 20px;
                                     background-color: {color_hex}; border-radius: 50%;
                                     border: 2px solid {border_color}; margin-right: 8px;">
                        </span>
                    </span>
                '''
            else:
                vehicle.plate_color_display = ''

    @api.depends('plate_number', 'plate_type')
    def _compute_plate_number_english(self):
        """Convert Arabic plate number to English format"""
        for vehicle in self:
            plate_type = vehicle.plate_type or 'saudi'
            if plate_type != 'saudi' or not vehicle.plate_number:
                vehicle.plate_number_english = False
                continue

            # Collect all Arabic letters and digits separately
            all_letters = []
            all_digits = []

            for char in vehicle.plate_number:
                if char in self.ALLOWED_ARABIC_DIGITS:
                    all_digits.append(self.ARABIC_DIGIT_MAP.get(char, char))
                elif char in self.ALLOWED_ARABIC_LETTERS:
                    all_letters.append(self.ARABIC_LETTER_MAP.get(char, char))
                elif char.isspace():
                    continue  # Skip spaces
                else:
                    # Keep other characters as is
                    all_letters.append(char)

            # Reverse the order of letters
            all_letters.reverse()

            # Reconstruct the plate with letters first, then digits
            result_parts = []
            if all_letters:
                result_parts.append(' '.join(all_letters))
            if all_digits:
                result_parts.append(''.join(all_digits))

            vehicle.plate_number_english = ' '.join(result_parts)

    @api.depends('plate_number', 'plate_number_english', 'plate_color', 'plate_type', 'plate_country_id')
    def _compute_plate_image(self):
        for vehicle in self:
            plate_type = vehicle.plate_type or 'saudi'
            if not vehicle.plate_number or Image is None:
                vehicle.plate_image = False
                continue

            try:
                if plate_type == 'saudi':
                    components = vehicle._prepare_plate_components(
                        vehicle.plate_number,
                        vehicle.plate_number_english,
                    )
                    vehicle.plate_image = vehicle._render_plate_image(components, vehicle.plate_color or 'white')
                else:
                    vehicle.plate_image = vehicle._render_foreign_plate_image(
                        vehicle.plate_number,
                        vehicle.plate_country_id,
                    )
            except Exception as exc:  # pragma: no cover - safeguard from Pillow failures
                _logger.exception('Failed to render plate image for %s: %s', vehicle.display_name, exc)
                vehicle.plate_image = False

    def _prepare_plate_components(self, plate_number, plate_number_english):
        """Split the plate into Arabic/English letters and digits for rendering."""
        letters_ar = ''.join(ch for ch in plate_number if ch in self.ALLOWED_ARABIC_LETTERS)
        digits_ar = ''.join(ch for ch in plate_number if ch in self.ALLOWED_ARABIC_DIGITS)

        english_value = plate_number_english or ''
        letters_en = ''.join(filter(str.isalpha, english_value)).upper()
        digits_en = ''.join(filter(str.isdigit, english_value))

        if not digits_en and digits_ar:
            digits_en = ''.join(self.ARABIC_DIGIT_MAP.get(ch, '') for ch in digits_ar)
        if not letters_en and letters_ar:
            # Convert Arabic letters to English and reverse the order for display
            english_letters = [self.ARABIC_LETTER_MAP.get(ch, '') for ch in letters_ar]
            english_letters.reverse()
            letters_en = ''.join(english_letters)

        return {
            'letters_ar': ' '.join(letters_ar).strip(),
            'digits_ar': digits_ar.strip(),
            'letters_en': ' '.join(letters_en).strip(),
            'digits_en': digits_en.strip(),
        }

    def _load_font(self, size, arabic=False, bold=False):
        """Try to load a TTF font with graceful fallback."""
        if ImageFont is None:
            return None

        candidates = self.ARABIC_FONT_CANDIDATES if arabic else self.LATIN_FONT_CANDIDATES
        if bold:
            bold_candidates = [path.replace('.ttf', 'Bold.ttf') for path in candidates if path]
            candidates = bold_candidates + candidates
        for path in candidates:
            if path and os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size=size)
                except Exception:
                    continue
        return ImageFont.load_default()

    def _load_saudi_emblem(self, target_width=100):
        """Load Saudi emblem image from static folder"""
        if Image is None:
            return None

        # Try to find the emblem image
        module_path = os.path.dirname(os.path.dirname(__file__))
        emblem_path = os.path.join(module_path, 'static', 'src', 'img', 'saudi_emblem.png')

        if not os.path.exists(emblem_path):
            _logger.warning(f'Saudi emblem not found at {emblem_path}')
            return None

        try:
            emblem = Image.open(emblem_path)
            # Resize maintaining aspect ratio
            aspect_ratio = emblem.height / emblem.width
            new_height = int(target_width * aspect_ratio)
            emblem = emblem.resize((target_width, new_height), Image.Resampling.LANCZOS)
            return emblem
        except Exception as e:
            _logger.exception(f'Failed to load Saudi emblem: {e}')
            return None

    def _load_country_flag(self, country_code, target_height=120):
        """Load a country flag image from Odoo base static assets."""
        if Image is None or not country_code:
            return None

        module_path = get_module_path('base')
        if not module_path:
            return None

        flag_path = os.path.join(
            module_path,
            'static',
            'img',
            'country_flags',
            f'{country_code.lower()}.png',
        )
        if not os.path.exists(flag_path):
            _logger.warning('Country flag not found at %s', flag_path)
            return None

        try:
            flag = Image.open(flag_path)
            aspect_ratio = flag.width / flag.height if flag.height else 1
            new_width = max(1, int(target_height * aspect_ratio))
            flag = flag.resize((new_width, target_height), Image.Resampling.LANCZOS)
            return flag
        except Exception as e:
            _logger.exception('Failed to load country flag: %s', e)
            return None

    def _render_plate_image(self, components, plate_color):
        if Image is None:
            return False

        width, height = 900, 460
        strip_width = int(width * 0.15)  # 15% for colored strip
        margin = 8
        border_color = '#000000'
        main_bg = self.MAIN_PLATE_BACKGROUND
        strip_color = self.PLATE_COLOR_STRIP.get(plate_color, '#F5D352')

        image = Image.new('RGB', (width, height), color=main_bg)
        draw = ImageDraw.Draw(image)

        outer_box = [(margin, margin), (width - margin, height - margin)]
        border_width = 6
        inner_border_width = 5
        grid_width = 5
        strip_line_width = 5
        if hasattr(draw, 'rounded_rectangle'):
            draw.rounded_rectangle(outer_box, radius=22, outline=border_color, width=border_width, fill=main_bg)
        else:
            draw.rectangle(outer_box, outline=border_color, width=border_width, fill=main_bg)

        strip_left = width - strip_width - margin
        main_box = [(margin + 6, margin + 6), (strip_left - 4, height - margin - 6)]
        strip_box = [(strip_left + 2, margin + 6), (width - margin - 6, height - margin - 6)]
        draw.rectangle(main_box, outline=border_color, width=inner_border_width, fill=main_bg)
        draw.rectangle(strip_box, outline=border_color, width=inner_border_width, fill=strip_color)

        main_left, main_top = main_box[0]
        main_right, main_bottom = main_box[1]
        mid_x = (main_left + main_right) / 2
        mid_y = (main_top + main_bottom) / 2
        draw.line([(mid_x, main_top), (mid_x, main_bottom)], fill=border_color, width=grid_width)
        draw.line([(main_left, mid_y), (main_right, mid_y)], fill=border_color, width=grid_width)

        arabic_digits_font = self._load_font(110, arabic=True, bold=True)
        arabic_letters_font = self._load_font(105, arabic=True, bold=True)
        latin_digits_font = self._load_font(110, arabic=False)
        latin_letters_font = self._load_font(95, arabic=False)
        strip_font_small = self._load_font(26, arabic=True)
        strip_font_large = self._load_font(44, arabic=False)

        def _quadrant(right=False, bottom=False, padding=32):
            x0 = mid_x if right else main_left
            x1 = main_right if right else mid_x
            y0 = mid_y if bottom else main_top
            y1 = main_bottom if bottom else mid_y
            return (x0 + padding, y0 + padding, x1 - padding, y1 - padding)

        def _draw_sequence(text, bbox, font, rtl=False, spacing_ratio=0.08, fill=border_color, y_offset=0):
            content = ''.join(text.split())
            if not content:
                return
            font = font or ImageFont.load_default()
            chars = list(content)

            def _metrics(char):
                if hasattr(draw, 'textbbox'):
                    x0, y0, x1, y1 = draw.textbbox((0, 0), char, font=font)
                else:
                    w, h = draw.textsize(char, font=font)
                    x0 = y0 = 0
                    x1, y1 = w, h
                return x0, y0, x1, y1

            char_info = [(_char, *_metrics(_char)) for _char in chars]
            spacing = spacing_ratio * (getattr(font, 'size', 100))
            total_width = sum(info[3] - info[1] for info in char_info) + spacing * (len(char_info) - 1 if len(char_info) > 1 else 0)
            center_x = (bbox[0] + bbox[2]) / 2
            center_y = (bbox[1] + bbox[3]) / 2 + y_offset
            if rtl:
                cursor_x = center_x + total_width / 2
                for index, (char, x0, y0, x1, y1) in enumerate(char_info):
                    char_w = x1 - x0
                    cursor_x -= char_w
                    draw.text((cursor_x - x0, center_y - (y0 + y1) / 2), char, font=font, fill=fill)
                    if index < len(char_info) - 1:
                        cursor_x -= spacing
            else:
                cursor_x = center_x - total_width / 2
                for index, (char, x0, y0, x1, y1) in enumerate(char_info):
                    char_w = x1 - x0
                    draw.text((cursor_x - x0, center_y - (y0 + y1) / 2), char, font=font, fill=fill)
                    cursor_x += char_w + (spacing if index < len(char_info) - 1 else 0)

        digits_ar_shift = 0
        letters_ar_shift = 0
        digits_en_shift = 0
        letters_en_shift = 0

        _draw_sequence(components['digits_ar'], _quadrant(), arabic_digits_font, spacing_ratio=0.12, y_offset=digits_ar_shift)
        _draw_sequence(components['letters_ar'], _quadrant(right=True), arabic_letters_font, rtl=True, spacing_ratio=0.12, y_offset=letters_ar_shift)
        _draw_sequence(components['digits_en'], _quadrant(bottom=True), latin_digits_font, spacing_ratio=0.12, y_offset=digits_en_shift)
        _draw_sequence(components['letters_en'], _quadrant(right=True, bottom=True), latin_letters_font, spacing_ratio=0.14, y_offset=letters_en_shift)

        # Draw Saudi emblem and text in the colored strip
        strip_center_x = (strip_box[0][0] + strip_box[1][0]) / 2
        strip_top = strip_box[0][1]
        strip_bottom = strip_box[1][1]

        # Load and paste Saudi emblem at the top - BIGGER SIZE
        emblem_img = self._load_saudi_emblem(target_width=120)
        if emblem_img:
            # Shift the emblem right by 0.1 cm (approximately 12 pixels at 300 DPI)
            emblem_x = int(strip_center_x - emblem_img.width / 2) + 12
            emblem_y = strip_top + 20
            # Paste with alpha channel if available
            if emblem_img.mode == 'RGBA':
                image.paste(emblem_img, (emblem_x, emblem_y), emblem_img)
            else:
                image.paste(emblem_img, (emblem_x, emblem_y))
            current_y = emblem_y + emblem_img.height + 10
        else:
            current_y = strip_top + 20

        # # Draw Arabic text "السعودية" (Saudi Arabia) - properly positioned
        # arabic_text = 'السعودية'
        # arabic_font_small = self._load_font(20, arabic=True, bold=False)
        # _draw_sequence(arabic_text,
        #                (strip_center_x - 55, current_y, strip_center_x + 55, current_y + 28),
        #                arabic_font_small, rtl=True, spacing_ratio=0.03)
        # current_y += 35

        # # Draw KSA letters stacked vertically
        # available_height = strip_bottom - current_y - 20
        # spacing = available_height / 3
        # for idx, letter in enumerate('KSA'):
        #     top = current_y + idx * spacing
        #     _draw_sequence(letter,
        #                    (strip_center_x - 50, top, strip_center_x + 50, top + 50),
        #                    strip_font_large, spacing_ratio=0)

        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        return base64.b64encode(buffer.getvalue())

    def _render_foreign_plate_image(self, plate_number, plate_country):
        if Image is None:
            return False

        width, height = 900, 460
        margin = 8
        border_color = '#000000'
        main_bg = '#F7F7F7'

        image = Image.new('RGB', (width, height), color=main_bg)
        draw = ImageDraw.Draw(image)

        outer_box = [(margin, margin), (width - margin, height - margin)]
        border_width = 6
        if hasattr(draw, 'rounded_rectangle'):
            draw.rounded_rectangle(outer_box, radius=22, outline=border_color, width=border_width, fill=main_bg)
        else:
            draw.rectangle(outer_box, outline=border_color, width=border_width, fill=main_bg)

        flag_area_width = int(width * 0.22)
        flag_area_right = margin + flag_area_width
        draw.line(
            [(flag_area_right, margin + 10), (flag_area_right, height - margin - 10)],
            fill=border_color,
            width=3,
        )

        flag = None
        country_code = plate_country.code if plate_country else False
        if country_code:
            flag = self._load_country_flag(country_code, target_height=120)

        if flag:
            flag_x = margin + (flag_area_width - flag.width) // 2
            flag_y = margin + 25
            if flag.mode == 'RGBA':
                image.paste(flag, (flag_x, flag_y), flag)
            else:
                image.paste(flag, (flag_x, flag_y))

        if country_code:
            code_font = self._load_font(36, arabic=False, bold=True)
            code_text = country_code.upper()
            if hasattr(draw, 'textbbox'):
                x0, y0, x1, y1 = draw.textbbox((0, 0), code_text, font=code_font)
                code_w = x1 - x0
                code_h = y1 - y0
            else:
                code_w, code_h = draw.textsize(code_text, font=code_font)
            code_x = margin + (flag_area_width - code_w) // 2
            code_y = margin + 25 + (flag.height if flag else 0) + 12
            draw.text((code_x, code_y), code_text, font=code_font, fill=border_color)

        plate_text = (plate_number or '').strip().upper()
        if plate_text:
            content_left = flag_area_right + 20
            content_right = width - margin - 20
            content_top = margin + 20
            content_bottom = height - margin - 20
            max_width = content_right - content_left
            max_height = content_bottom - content_top

            def _measure(text, font):
                if hasattr(draw, 'textbbox'):
                    x0, y0, x1, y1 = draw.textbbox((0, 0), text, font=font)
                    return x1 - x0, y1 - y0
                return draw.textsize(text, font=font)

            font_size = 140
            plate_font = self._load_font(font_size, arabic=False, bold=True)
            text_w, text_h = _measure(plate_text, plate_font)
            while (text_w > max_width or text_h > max_height) and font_size > 40:
                font_size -= 6
                plate_font = self._load_font(font_size, arabic=False, bold=True)
                text_w, text_h = _measure(plate_text, plate_font)

            center_x = (content_left + content_right) / 2
            center_y = (content_top + content_bottom) / 2
            text_x = int(center_x - text_w / 2)
            text_y = int(center_y - text_h / 2)
            draw.text((text_x, text_y), plate_text, font=plate_font, fill=border_color)

        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        return base64.b64encode(buffer.getvalue())

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('plate_number'):
                plate_type = vals.get('plate_type') or 'saudi'
                vals['plate_number'] = self._normalize_plate_number(vals['plate_number'], plate_type=plate_type)
                if plate_type == 'foreign':
                    vals['plate_color'] = False
            elif 'plate_number' in vals:
                raise ValidationError(_('Plate number cannot be empty.'))
        return super().create(vals_list)

    def write(self, vals):
        if 'plate_number' in vals or 'plate_type' in vals:
            for vehicle in self:
                record_vals = vals.copy()
                plate_type = record_vals.get('plate_type', vehicle.plate_type or 'saudi')
                if plate_type == 'foreign':
                    record_vals['plate_color'] = False
                if 'plate_number' in record_vals:
                    if record_vals['plate_number']:
                        record_vals['plate_number'] = self._normalize_plate_number(
                            record_vals['plate_number'],
                            plate_type=plate_type,
                        )
                    else:
                        raise ValidationError(_('Plate number cannot be empty.'))
                elif 'plate_type' in record_vals and vehicle.plate_number:
                    record_vals['plate_number'] = self._normalize_plate_number(
                        vehicle.plate_number,
                        plate_type=plate_type,
                    )
                super(WorkshopVehicle, vehicle).write(record_vals)
            return True
        return super().write(vals)

    def _search_plate_number(self, operator, value):
        if not value:
            return []

        domains = []

        # Search on plate_number_search with token (primary search)
        token = self._prepare_plate_search_token(value)
        if token:
            domains.append(('plate_number_search', operator, token))

        # For normalized value, also search on plate_number_search
        normalized_value = self._normalize_saudi_plate(value, raise_if_invalid=False)
        if normalized_value and normalized_value != value:
            normalized_token = self._prepare_plate_search_token(normalized_value)
            if normalized_token and normalized_token != token:
                domains.append(('plate_number_search', operator, normalized_token))

        if not domains:
            return []

        # Build OR domain manually to avoid recursion
        if len(domains) == 1:
            return [domains[0]]
        elif len(domains) == 2:
            return ['|', domains[0], domains[1]]
        else:
            result = ['|', domains[0]]
            for d in domains[1:-1]:
                result.extend(['|', d])
            result.append(domains[-1])
            return result

    def _search_owner_id(self, operator, value):
        """Custom search to allow searching owner by name/phone while keeping normal lookups intact."""
        # Preserve default behavior for direct lookups (ids, equality, any-domain, etc.)
        direct_operators = {'=', '!=', 'in', 'not in', 'any', 'any!', 'not any', 'not any!'}
        if operator in direct_operators:
            return [('owner_id', operator, value)]

        # For text searches, search partner by name/phone/mobile then map back to owner_id
        text_ops = {'ilike', 'like', '=ilike', '=like', 'not ilike', 'not like'}
        if operator in text_ops:
            partner_model = self.env['res.partner']
            domains = [
                [('name', operator, value)],
                [('phone', operator, value)],
            ]
            if 'mobile' in partner_model._fields:
                domains.append([('mobile', operator, value)])
            search_domain = expression.OR(domains)
            partner_ids = partner_model.search(search_domain).ids
            return [('owner_id', 'in', partner_ids)] if partner_ids else [('id', '=', 0)]

        # Fallback to default semantics
        return [('owner_id', operator, value)]

    @api.constrains('plate_number')
    def _check_plate_number(self):
        for vehicle in self:
            if vehicle.plate_number:
                plate_type = vehicle.plate_type or 'saudi'
                normalized_plate = self._normalize_plate_number(vehicle.plate_number, plate_type=plate_type)
                token = self._prepare_plate_search_token(normalized_plate)
                # Enforce uniqueness at Python level (including all records regardless of state)
                duplicate_domain = [
                    ('id', '!=', vehicle.id or 0),
                    ('plate_number_search', '=', token),
                    ('plate_type', '=', plate_type),
                ]
                if plate_type == 'foreign':
                    duplicate_domain.append(('plate_country_id', '=', vehicle.plate_country_id.id or False))
                if self.search_count(duplicate_domain):
                    raise ValidationError(_('Plate number must be unique; this car is already added.'))

    @api.constrains('plate_type', 'plate_country_id', 'plate_color')
    def _check_plate_requirements(self):
        for vehicle in self:
            plate_type = vehicle.plate_type or 'saudi'
            if plate_type == 'foreign':
                if not vehicle.plate_country_id:
                    raise ValidationError(_('Plate country is required for non-Saudi plates.'))
            else:
                if not vehicle.plate_color:
                    raise ValidationError(_('Plate color is required for Saudi plates.'))

    @api.constrains('year')
    def _check_year(self):
        for vehicle in self:
            if vehicle.year:
                current_year = fields.Date.today().year
                if vehicle.year > current_year + 1:
                    raise ValidationError(_('Manufacturing year cannot be in the future.'))
                if vehicle.year < 1900:
                    raise ValidationError(_('Manufacturing year must be after 1900.'))

    def action_view_services(self):
        """View all services for this vehicle"""
        self.ensure_one()
        return {
            'name': _('Services for %s', self.name),
            'type': 'ir.actions.act_window',
            'res_model': 'car.service',
            'view_mode': 'list,form',
            'domain': [('vehicle_id', '=', self.id)],
            'context': {
                'default_vehicle_id': self.id,
                'default_partner_id': self.owner_id.id,
                'default_odometer_reading': self.odometer,
            },
        }

    def action_create_service(self):
        """Create a new service for this vehicle"""
        self.ensure_one()
        return {
            'name': _('Create Service for %s', self.name),
            'type': 'ir.actions.act_window',
            'res_model': 'create.service.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_vehicle_id': self.id,
                'default_partner_id': self.owner_id.id,
                'default_odometer_reading': self.odometer,
            },
        }

    def _compute_display_name(self):
        for vehicle in self:
            name = vehicle.plate_number or vehicle.name or 'New Vehicle'
            if vehicle.brand_id and vehicle.model_id:
                name = f"{vehicle.plate_number} - {vehicle.brand_id.name} {vehicle.model_id.name}"
            vehicle.display_name = name

    def name_search(self, name='', args=None, operator='ilike', limit=100):
        args = args or []
        domain = []

        if name:
            # Search by plate, vehicle name, owner name, owner phone, owner mobile
            plate_domain = self._search_plate_number(operator, name)
            
            domains_to_combine = [
                [('name', operator, name)],
                [('owner_id.name', operator, name)],
                [('owner_id.phone', operator, name)],
            ]
            
            if plate_domain:
                domains_to_combine.append(plate_domain)
                
            domain = expression.OR(domains_to_combine)

        search_domain = expression.AND([domain, args]) if domain else args
        vehicles = self.search(search_domain, limit=limit)
        return [(v.id, v.display_name) for v in vehicles]
