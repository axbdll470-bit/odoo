/** @odoo-module **/

import { Dialog } from "@web/core/dialog/dialog";
import { Component, xml } from "@odoo/owl";

export class AlternativeSelectionDialog extends Component {
    static template = "egypos_alternative_product_sales.AlternativeSelectionDialog";
    static components = { Dialog };
    static props = {
        close: Function,
        alternatives: Array,
        onSelect: Function,
        isAuto: { type: Boolean, optional: true },
        title: { type: String, optional: true },
        autoMessage: { type: String, optional: true },
        onHandLabel: { type: String, optional: true },
        forecastLabel: { type: String, optional: true },
        closeLabel: { type: String, optional: true },
    };

    selectAlternative(alt) {
        this.props.onSelect(alt);
        this.props.close();
    }
}
