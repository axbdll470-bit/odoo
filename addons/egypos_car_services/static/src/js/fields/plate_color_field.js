/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";
import { _t } from "@web/core/l10n/translation";

/**
 * Custom field widget for plate color selection with color swatches
 */
export class PlateColorField extends Component {
    static template = "egypos_car_services.PlateColorField";
    static props = {
        ...standardFieldProps,
    };

    setup() {
        this.colorOptions = [
            { value: 'white', label: _t('White'), color: '#FFFFFF', border: '#000000' },
            { value: 'yellow', label: _t('Yellow'), color: '#F5D352', border: '#F5D352' },
            { value: 'blue', label: _t('Blue'), color: '#2175D9', border: '#2175D9' },
            { value: 'green', label: _t('Green'), color: '#1E8A44', border: '#1E8A44' },
            { value: 'silver', label: _t('Silver'), color: '#BFC3C7', border: '#BFC3C7' },
        ];
    }

    /**
     * Check if field is required
     */
    get isRequired() {
        return this.props.record.fields[this.props.name]?.required || false;
    }

    /**
     * Get the current value from the record
     */
    get value() {
        return this.props.record.data[this.props.name] || false;
    }

    /**
     * Get the currently selected color option
     */
    get selectedOption() {
        if (!this.value) {
            return null;
        }
        return this.colorOptions.find(opt => opt.value === this.value) || null;
    }

    /**
     * Handle color selection
     */
    onColorSelect(value) {
        if (!this.props.readonly) {
            this.props.record.update({ [this.props.name]: value });
        }
    }

    /**
     * Check if a color option is selected
     */
    isSelected(value) {
        return this.value === value;
    }
}

export const plateColorField = {
    component: PlateColorField,
    displayName: _t("Plate Color"),
    supportedTypes: ["selection"],
};

registry.category("fields").add("plate_color_widget", plateColorField);