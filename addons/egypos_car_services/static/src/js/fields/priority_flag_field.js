/** @odoo-module **/

import { Component, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";
import { _t } from "@web/core/l10n/translation";

/**
 * Priority Flag Widget
 * Displays a flag icon with dropdown for selecting priority levels
 * Similar to the priority widget in the image with colored flags
 */
export class PriorityFlagField extends Component {
    static template = "egypos_car_services.PriorityFlagField";
    static props = {
        ...standardFieldProps,
    };

    setup() {
        this.state = useState({
            showDropdown: false,
        });

        // Priority options with colors matching the image
        this.priorities = [
            { value: '3', label: _t('High'), color: '#e74c3c', icon: 'fa-flag' },      // Red
            { value: '2', label: _t('Medium'), color: '#f39c12', icon: 'fa-flag' },    // Orange/Yellow
            { value: '1', label: _t('Low'), color: '#3498db', icon: 'fa-flag' },       // Blue
            { value: '0', label: _t('None'), color: '#95a5a6', icon: 'fa-flag-o' },    // Gray (outline)
        ];
    }

    /**
     * Get the current value from the record
     */
    get value() {
        return this.props.record.data[this.props.name] || '0';
    }

    /**
     * Get the current priority object
     */
    get currentPriority() {
        return this.priorities.find(p => p.value === this.value) || this.priorities[3];
    }

    /**
     * Toggle dropdown visibility
     */
    toggleDropdown(ev) {
        if (this.props.readonly) {
            return;
        }
        ev.stopPropagation();
        this.state.showDropdown = !this.state.showDropdown;

        // Close dropdown when clicking outside
        if (this.state.showDropdown) {
            const closeHandler = (e) => {
                if (!ev.target.closest('.o_priority_flag_dropdown')) {
                    this.state.showDropdown = false;
                    document.removeEventListener('click', closeHandler);
                }
            };
            setTimeout(() => {
                document.addEventListener('click', closeHandler);
            }, 0);
        }
    }

    /**
     * Select a priority level
     */
    selectPriority(priority, ev) {
        if (this.props.readonly) {
            return;
        }
        ev.stopPropagation();
        this.props.record.update({ [this.props.name]: priority.value });
        this.state.showDropdown = false;
    }

    /**
     * Check if a priority is selected
     */
    isSelected(priority) {
        return this.value === priority.value;
    }
}

export const priorityFlagField = {
    component: PriorityFlagField,
    displayName: _t("Priority Flag"),
    supportedTypes: ["selection"],
};

registry.category("fields").add("priority_flag", priorityFlagField);
