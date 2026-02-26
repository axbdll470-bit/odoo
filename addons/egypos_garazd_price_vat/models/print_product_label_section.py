from odoo import _lt, api, fields, models


class PrintProductLabelSection(models.Model):
    _inherit = "print.product.label.section"

    type = fields.Selection(
        selection_add=[("price_with_vat", "Price with VAT")],
        ondelete={"price_with_vat": "set default"},
    )

    def _get_price_with_vat_value(self, label, pricelist=False, min_quantity=1.0) -> str:
        self.ensure_one()
        section = self
        product = label.product_id

        if pricelist:
            price = pricelist._get_product_price(product, min_quantity)
            currency = pricelist.currency_id
        else:
            price = label.price
            currency = label.currency_id

        currency = currency or product.currency_id
        company = label.company_id or self.env.company
        partner = label.partner_id

        taxes = product.taxes_id.filtered(lambda tax: tax.company_id == company)
        if partner and partner.property_account_position_id:
            taxes = partner.property_account_position_id.map_tax(taxes, product, partner)

        if taxes:
            price = taxes.with_company(company).compute_all(
                price,
                currency=currency,
                quantity=min_quantity,
                product=product,
                partner=partner,
            )["total_included"]

        value = section.process_price_value(label, price, currency=currency)
        value = section._format_digit_value(value)

        if section.currency_position != "none":
            before = (
                section.currency_position == "before"
                or section.currency_position == "default"
                and currency.position == "before"
            )
            value = f"{currency.symbol} {value}" if before else f"{value} {currency.symbol}"

        return value

    def _get_value(self, label):
        self.ensure_one()
        if self.type == "price_with_vat":
            return self._get_price_with_vat_value(label, label.wizard_id.pricelist_id)
        return super()._get_value(label)

    @api.depends(
        "type",
        "value",
        "field_id",
        "field_id.field_description",
        "relation_field_id",
        "relation_field_id.field_description",
        "widget",
        "special_type",
    )
    def _compute_display_name(self):
        super()._compute_display_name()
        for section in self.filtered(lambda s: s.type == "price_with_vat"):
            section.display_name = "%s%s" % (
                _lt("Price with VAT"),
                section.widget and (" (widget: %s)" % section.widget) or "",
            )
