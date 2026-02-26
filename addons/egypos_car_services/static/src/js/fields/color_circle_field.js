/** @odoo-module **/

import { Component, onWillUpdateProps, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";
import { _t } from "@web/core/l10n/translation";

/**
 * Simple color field widget with color palette
 */
export class ColorCircleField extends Component {
    static template = "egypos_car_services.ColorCircleField";
    static props = {
        ...standardFieldProps,
    };

    setup() {
        // Simple state - just for palette visibility
        this.state = useState({
            showPalette: false,
            isFetchingColor: false,
            resolvedColor: null,
            showSuggestions: false,
            suggestions: [],
        });

        // Most common car colors worldwide (needs to exist before lookups)
        this.carColors = [
            { name: 'White', color: '#FFFFFF' },
            { name: 'Black', color: '#000000' },
            { name: 'Silver', color: '#C0C0C0' },
            { name: 'Gray', color: '#808080' },
            { name: 'Blue', color: '#1E90FF' },
            { name: 'Red', color: '#DC143C' },
            { name: 'Brown', color: '#8B4513' },
            { name: 'Gold', color: '#FFD700' },
            { name: 'Green', color: '#228B22' },
            { name: 'Beige', color: '#F5F5DC' },
            { name: 'Cream', color: '#FFFDD0' },
            { name: 'Navy', color: '#001F3F' }
        ];

        this.extendedCarColors = [
            { name: 'Pearl White', color: '#f6f4f0' },
            { name: 'Ivory Snow', color: '#fdf5e6' },
            { name: 'Glacier White', color: '#eef4fb' },
            { name: 'Satin Silver', color: '#d6dbe0' },
            { name: 'Gunmetal Grey', color: '#555c66' },
            { name: 'Magnetic Gray', color: '#4f5358' },
            { name: 'Graphite', color: '#3f4246' },
            { name: 'Charcoal Mist', color: '#2b2d30' },
            { name: 'Midnight Black', color: '#121214' },
            { name: 'Obsidian', color: '#1a1a1d' },
            { name: 'Storm Blue', color: '#24364c' },
            { name: 'Midnight Blue', color: '#14213d' },
            { name: 'Deep Sea Blue', color: '#0b3d91' },
            { name: 'Nautical Blue', color: '#1f4f82' },
            { name: 'Electric Blue', color: '#1b6ca8' },
            { name: 'Skyline Blue', color: '#5ea3d1' },
            { name: 'Ice Blue', color: '#c5e9ff' },
            { name: 'Slate Blue', color: '#4d6a9a' },
            { name: 'Indigo Night', color: '#1a2b5f' },
            { name: 'Royal Purple', color: '#4c2b63' },
            { name: 'Amethyst', color: '#6f42c1' },
            { name: 'Plum', color: '#5e315b' },
            { name: 'Burgundy', color: '#800020' },
            { name: 'Maroon', color: '#6b1b1a' },
            { name: 'Crimson', color: '#b11226' },
            { name: 'Ruby Red', color: '#9b111e' },
            { name: 'Candy Apple Red', color: '#d90429' },
            { name: 'Sunset Orange', color: '#f55c3d' },
            { name: 'Copper Orange', color: '#b25f2e' },
            { name: 'Burnt Orange', color: '#c04e24' },
            { name: 'Sahara Gold', color: '#c6913e' },
            { name: 'Bronze', color: '#b08d57' },
            { name: 'Champagne', color: '#e6d3b1' },
            { name: 'Desert Sand', color: '#d9c3a3' },
            { name: 'Khaki', color: '#c3b091' },
            { name: 'Olive Green', color: '#556b2f' },
            { name: 'Army Green', color: '#4b5320' },
            { name: 'Forest Green', color: '#0b6623' },
            { name: 'Emerald Green', color: '#2ecc71' },
            { name: 'Lime Green', color: '#a4c639' },
            { name: 'Mint Green', color: '#b7efc5' },
            { name: 'Seafoam', color: '#bfe4d7' },
            { name: 'Teal', color: '#008080' },
            { name: 'Turquoise', color: '#40e0d0' },
            { name: 'Aqua Blue', color: '#00bcd4' },
            { name: 'Petrol Blue', color: '#004953' },
            { name: 'Smoke Quartz', color: '#746c70' },
            { name: 'Titanium', color: '#8d9093' },
            { name: 'Steel Blue', color: '#4682b4' },
            { name: 'Frost Grey', color: '#cfd6dc' },
            { name: 'Jet Black', color: '#0a0a0a' },
            { name: 'Phantom Black', color: '#050505' },
            { name: 'Crystal Black', color: '#111112' },
            { name: 'Shadow Black', color: '#1b1b1e' },
            { name: 'Raven', color: '#1c1b22' },
            { name: 'Steel Black', color: '#2a2a2f' },
            { name: 'Arctic White', color: '#f9fbff' },
            { name: 'Polar Silver', color: '#e2e8ee' },
            { name: 'Mercury Gray', color: '#979ca3' },
            { name: 'Shadow Gray', color: '#6e7178' },
            { name: 'Cement Gray', color: '#7d7f83' },
            { name: 'Flint Gray', color: '#5f6368' },
            { name: 'Sunshine Yellow', color: '#ffe14d' },
            { name: 'Canary Yellow', color: '#ffd300' },
            { name: 'Mustard Yellow', color: '#dcae1d' },
            { name: 'Solar Flare', color: '#ff9636' },
            { name: 'Coral', color: '#ff6f61' },
            { name: 'Rose Gold', color: '#e0a899' },
            { name: 'Blush Pink', color: '#f7c6c7' },
            { name: 'Cherry Blossom', color: '#ffb7c5' },
            { name: 'Magenta', color: '#d81b60' },
            { name: 'Lavender Mist', color: '#c3aed6' },
            { name: 'Lilac', color: '#b497bd' },
            { name: 'Pearl Blue', color: '#91b8d4' },
            { name: 'Azure Mist', color: '#cfe8ff' },
            { name: 'Denim Blue', color: '#1d4e89' },
            { name: 'Regal Blue', color: '#123c69' },
            { name: 'Harbor Blue', color: '#2f6690' },
            { name: 'Baltic Blue', color: '#1f456e' },
            { name: 'Lagoon Blue', color: '#007ea7' },
            { name: 'Oceanic Teal', color: '#066a75' },
            { name: 'Seaside Teal', color: '#128a8a' },
            { name: 'Verdant Green', color: '#3f8a5d' },
            { name: 'Pistachio', color: '#c5e3bf' },
            { name: 'Pine Green', color: '#0a4d3c' },
            { name: 'Hunter Green', color: '#355e3b' },
            { name: 'Mocha', color: '#876551' },
            { name: 'Espresso', color: '#36241d' },
            { name: 'Chestnut', color: '#7b3f00' },
            { name: 'Walnut', color: '#5b3a29' },
            { name: 'Maple Brown', color: '#c47d3c' },
            { name: 'Sandstone', color: '#c2a083' },
            { name: 'Mojave Sand', color: '#b49774' },
            { name: 'Stone Beige', color: '#d0c0aa' },
            { name: 'Cloud Gray', color: '#d9dce1' },
            { name: 'Lunar Gray', color: '#b4b9c0' },
            { name: 'Obsidian Blue', color: '#001f54' },
            { name: 'Cobalt Blue', color: '#0047ab' },
            { name: 'Sapphire', color: '#0f52ba' },
            { name: 'Pacific Blue', color: '#1ca3ec' },
            { name: 'Cerulean', color: '#007ba7' },
            { name: 'Deep Teal', color: '#014d4e' },
            { name: 'Moss Green', color: '#8a9a5b' },
            { name: 'Fern Green', color: '#4f7942' },
            { name: 'Citron', color: '#9fa91f' },
            { name: 'Amber', color: '#ffbf00' },
            { name: 'Butterscotch', color: '#eda85b' },
            { name: 'Apricot', color: '#f7b267' },
            { name: 'Terracotta', color: '#b04a2e' },
            { name: 'Mahogany', color: '#4a2511' },
            { name: 'Cinnamon', color: '#a0522d' },
            { name: 'Clay', color: '#b76e79' },
            { name: 'Dusty Rose', color: '#caa0a0' },
            { name: 'Mulberry', color: '#70193d' },
            { name: 'Wine Red', color: '#722f37' },
            { name: 'Rosso Corsa', color: '#d40000' },
            { name: 'Flamingo Pink', color: '#fc8eac' },
            { name: 'Snow Drift', color: '#f7fbff' },
            { name: 'Pearl Grey', color: '#c6c8cd' },
            { name: 'Slate Stone', color: '#7a838d' }
        ];

        this.allKnownColors = [...this.carColors, ...this.extendedCarColors];
        this._suggestionBlurTimeout = null;
        this._colorFetchToken = 0;
        this._canvasCtx = null;
        this.lookupExternalColor(this.value);

        onWillUpdateProps((nextProps) => {
            const nextValue = nextProps.record.data[nextProps.name];
            const currentValue = this.value;
            if ((nextValue || '').toLowerCase() !== (currentValue || '').toLowerCase()) {
                this.lookupExternalColor(nextValue);
            }
        });
    }

    /**
     * Get the current value from the record
     */
    get value() {
        return this.props.record.data[this.props.name] || '';
    }

    /**
     * Handle color input change
     */
    onColorInput(ev) {
        if (this.props.readonly) {
            return;
        }
        const newValue = ev.target.value;
        this.props.record.update({ [this.props.name]: newValue });
        this.lookupExternalColor(newValue);
        this.updateSuggestions(newValue);
    }

    onInputFocus() {
        if (this.props.readonly) {
            return;
        }
        if (this._suggestionBlurTimeout) {
            clearTimeout(this._suggestionBlurTimeout);
            this._suggestionBlurTimeout = null;
        }
        if (this.state.suggestions.length) {
            this.state.showSuggestions = true;
        } else {
            this.updateSuggestions(this.value);
        }
    }

    onInputBlur() {
        if (this.props.readonly) {
            return;
        }
        this._suggestionBlurTimeout = setTimeout(() => {
            this.hideSuggestions();
        }, 120);
    }

    /**
     * Open palette - ONLY OPEN
     */
    openPalette() {
        if (!this.props.readonly) {
            this.hideSuggestions();
            this.state.showPalette = true;
        }
    }

    togglePalette() {
        if (this.props.readonly) {
            return;
        }
        this.hideSuggestions();
        this.state.showPalette = !this.state.showPalette;
    }

    /**
     * Close palette - ONLY CLOSE  
     */
    closePalette() {
        if (this.state.showPalette) {
            this.state.showPalette = false;
        }
    }

    /**
     * Select a color from the palette
     */
    selectColor(colorName) {
        if (!this.props.readonly) {
            this.props.record.update({ [this.props.name]: colorName });
            this.closePalette();
            this.hideSuggestions();
            this.lookupExternalColor(colorName);
        }
    }

    /**
     * Clear color selection
     */
    clearColor() {
        if (!this.props.readonly) {
            this.props.record.update({ [this.props.name]: '' });
            this.hideSuggestions();
            this.updateSuggestions('');
        }
    }

    /**
     * Get display color for the circle
     */
    get displayColor() {
        const value = (this.value || '').trim();
        if (!value) {
            return '#ccc';
        }

        const found = this.findKnownColor(value);
        if (found) {
            return found.color;
        }

        if (this.isHexValue(value)) {
            return value;
        }

        if (this.state.resolvedColor && this.state.resolvedColor.name.toLowerCase() === value.toLowerCase()) {
            return this.state.resolvedColor.hex;
        }

        return '#ccc';
    }

    isSelectedColor(colorName) {
        return (this.value || '').toLowerCase() === (colorName || '').toLowerCase();
    }

    isHexValue(value) {
        return /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(value);
    }

    findKnownColor(rawValue) {
        const value = (rawValue || '').toLowerCase();
        return this.allKnownColors.find((c) => c.name.toLowerCase() === value);
    }

    isKnownColorName(rawValue) {
        return Boolean(this.findKnownColor(rawValue));
    }

    async lookupExternalColor(rawValue) {
        const value = (rawValue || '').trim();
        const fetchToken = ++this._colorFetchToken;

        if (!value) {
            this.state.isFetchingColor = false;
            this.state.resolvedColor = null;
            return;
        }

        if (this.isHexValue(value) || this.isKnownColorName(value)) {
            this.state.isFetchingColor = false;
            this.state.resolvedColor = null;
            return;
        }

        const localHex = this.resolveColorViaCanvas(value);
        if (localHex) {
            this.state.isFetchingColor = false;
            this.state.resolvedColor = { name: value, hex: localHex };
            return;
        }

        if (typeof fetch === 'undefined') {
            this.state.isFetchingColor = false;
            this.state.resolvedColor = null;
            return;
        }

        this.state.isFetchingColor = true;

        try {
            const response = await fetch(`https://www.thecolorapi.com/name?format=json&name=${encodeURIComponent(value)}`);
            if (fetchToken !== this._colorFetchToken) {
                return;
            }
            if (!response.ok) {
                throw new Error('Color API error');
            }
            const payload = await response.json();
            const hexValue = payload?.hex?.value;
            if (hexValue) {
                this.state.resolvedColor = { name: value, hex: hexValue };
            } else {
                this.state.resolvedColor = null;
            }
        } catch (error) {
            console.warn('Unable to resolve color from API', error);
            if (fetchToken === this._colorFetchToken) {
                this.state.resolvedColor = null;
            }
        } finally {
            if (fetchToken === this._colorFetchToken) {
                this.state.isFetchingColor = false;
            }
        }
    }

    updateSuggestions(rawValue) {
        const value = (rawValue || '').trim().toLowerCase();

        if (!value || value.startsWith('#')) {
            this.state.suggestions = [];
            this.state.showSuggestions = false;
            return;
        }

        const matches = this.allKnownColors
            .filter((color) => color.name.toLowerCase().includes(value))
            .slice(0, 8);

        this.state.suggestions = matches;
        this.state.showSuggestions = matches.length > 0;
    }

    hideSuggestions() {
        if (this._suggestionBlurTimeout) {
            clearTimeout(this._suggestionBlurTimeout);
            this._suggestionBlurTimeout = null;
        }
        this.state.showSuggestions = false;
    }

    selectSuggestion(colorName) {
        if (this.props.readonly) {
            return;
        }
        this.props.record.update({ [this.props.name]: colorName });
        this.lookupExternalColor(colorName);
        this.hideSuggestions();
    }

    resolveColorViaCanvas(value) {
        if (typeof document === 'undefined') {
            return null;
        }

        try {
            if (!this._canvasCtx) {
                const canvas = document.createElement('canvas');
                this._canvasCtx = canvas.getContext('2d');
            }
            if (!this._canvasCtx) {
                return null;
            }
            this._canvasCtx.fillStyle = '#000000';
            this._canvasCtx.fillStyle = value;
            const resolved = this._canvasCtx.fillStyle;
            return this.isHexValue(resolved) ? resolved : null;
        } catch (error) {
            return null;
        }
    }
}

export const colorCircleField = {
    component: ColorCircleField,
    displayName: _t("Color Palette"),
    supportedTypes: ["char"],
};

registry.category("fields").add("color_circle_widget", colorCircleField);
