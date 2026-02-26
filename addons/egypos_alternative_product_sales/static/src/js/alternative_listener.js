/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { _t } from "@web/core/l10n/translation";
import { useRecordObserver } from "@web/model/relational_model/utils";
import { standardFieldProps } from "@web/views/fields/standard_field_props";
import { Component, onWillUpdateProps, onMounted } from "@odoo/owl";
import { AlternativeSelectionDialog } from "./alternative_dialog";

export class AlternativeListenerField extends Component {
    static template = "egypos_alternative_product_sales.AlternativeListenerField";
    static props = {
        ...standardFieldProps,
    };

    setup() {
        this.action = useService("action");
        this.orm = useService("orm");
        this.dialog = useService("dialog");
        this.notification = useService("notification");

        this.lastProductId = null;
        this.processed = false;
        this.selectAlternativeLabel = _t("Select Alternative");

        useRecordObserver((record) => {
            this.checkAndPopup(record);
        });

        onMounted(() => {
            this.checkAndPopup();
        });

        onWillUpdateProps((nextProps) => {
            const record = nextProps.record;
            this.checkAndPopup(record);
        });
    }

    async checkAndPopup(record = this.props.record) {
        const data = record.data;
        let productId = data.product_id;
        if (Array.isArray(productId)) {
            productId = productId[0];
        } else if (productId && typeof productId === 'object' && productId.id) {
            productId = productId.id;
        }

        if (!productId) return;

        if (this.lastProductId !== productId) {
            this.processed = false;
            this.lastProductId = productId;
        }

        if (this.processed) return;

        if (!data.egypos_has_alternatives) return;

        // Red flag logic
        let isRed = false;
        const qty = data.product_uom_qty !== undefined ? data.product_uom_qty : data.quantity;
        if (data.virtual_available_at_date !== undefined && qty !== undefined) {
            if (data.virtual_available_at_date < qty) {
                // Also ensure qty > 0 to avoid popup on empty line creation
                if (qty > 0) {
                    isRed = true;
                }
            }
        }

        if (isRed) {
            this.processed = true;
            await this.openAlternativeDialog(true);
        }
    }

    async openAlternativeDialog(isAuto = false) {
        const record = this.props.record;
        const data = record.data;
        let productId = data.product_id;
        if (Array.isArray(productId)) {
            productId = productId[0];
        } else if (productId && typeof productId === 'object' && productId.id) {
            productId = productId.id;
        }

        if (!productId) return;

        // Fetch alternatives from server
        // We use the model method but we want the data directly.
        // Let's call a method that returns a list of dictionaries.
        // Or simple search_read on product.product if we know the IDs?
        // But the mapping is complex (template vs variant).
        // Let's rely on 'get_egypos_alternatives' returning IDs, then read them.

        // Better: add a helper on the model to return full data.

        try {
            // We can resolve the alternatives IDs first.
            // Since we are in JS, we can just call search_read if we had the IDs.
            // But we need to call logic.
            // Let's call a helper 'get_alternatives_data' on product.product

            // To call a method on a specific product ID:
            const alternativesData = await this.orm.call(
                'product.product',
                'get_egypos_alternatives_data',
                [productId]
            );

            if (alternativesData && alternativesData.length > 0) {
                this.dialog.add(AlternativeSelectionDialog, {
                    title: _t("Select Alternative Product"),
                    autoMessage: _t("This product is out of stock. Please select an alternative if desired."),
                    onHandLabel: _t("On Hand"),
                    forecastLabel: _t("Forecast"),
                    closeLabel: _t("Close"),
                    alternatives: alternativesData,
                    isAuto: isAuto,
                    onSelect: (alt) => {
                        this.onAlternativeSelected(alt);
                    }
                });
            } else if (!isAuto) {
                this.notification.add(_t("No alternative products found."), { type: "info" });
            }
        } catch (e) {
            console.error("Error fetching alternatives", e);
        }
    }

    async onAlternativeSelected(alt) {
        // Update the line
        // alt is {id: ..., display_name: ...}
        const record = this.props.record;

        // Update product_id.
        // For Many2one, we pass [id, name] or just id.
        await record.update({ product_id: { id: alt.id, display_name: alt.display_name } });

        // Reset processed flag so if they pick another bad one, it doesn't loop? 
        // Or if the new one is also Red, should it popup?
        // Maybe yes.
        this.processed = false;
    }

    onButtonClick(ev) {
        ev.stopPropagation(); // prevent row selection if in list
        this.openAlternativeDialog(false);
    }
}

export const alternativeListenerField = {
    component: AlternativeListenerField,
    supportedTypes: ["boolean"],
};

registry.category("fields").add("egypos_alternative_listener", alternativeListenerField);
