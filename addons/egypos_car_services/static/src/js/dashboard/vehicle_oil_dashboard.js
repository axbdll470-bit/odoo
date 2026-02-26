/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class VehicleOilDashboard extends Component {
    static template = "egypos_car_services.VehicleOilDashboard";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");

        this.state = useState({
            loading: true,
            brandId: "",
            oilType: "",
            data: {
                kpis: {
                    total_entries: 0,
                    total_brands: 0,
                    total_models: 0,
                    avg_engine_oil_qty: 0,
                    avg_with_filter_qty: 0,
                },
                filters: {
                    brands: [],
                    oil_types: [],
                },
                oil_type_stats: [],
                rows: [],
                total_rows: 0,
            },
        });

        onWillStart(async () => {
            await this.loadDashboardData();
        });
    }

    async loadDashboardData() {
        this.state.loading = true;
        try {
            const data = await this.orm.call("workshop.vehicle.oil.guide", "get_oil_dashboard_data", [], {
                brand_id: this.state.brandId ? Number(this.state.brandId) : false,
                oil_type: this.state.oilType || false,
            });
            if (data) {
                this.state.data = data;
            }
        } finally {
            this.state.loading = false;
        }
    }

    async onBrandChange(ev) {
        this.state.brandId = ev.target.value || "";
        await this.loadDashboardData();
    }

    async onOilTypeChange(ev) {
        this.state.oilType = ev.target.value || "";
        await this.loadDashboardData();
    }

    resetFilters() {
        this.state.brandId = "";
        this.state.oilType = "";
        this.loadDashboardData();
    }

    async openGuideList() {
        const additionalContext = {};
        if (this.state.brandId) {
            additionalContext.search_default_brand_id = Number(this.state.brandId);
        }
        if (this.state.oilType) {
            additionalContext.search_default_recommended_oil_type = this.state.oilType;
        }
        this.action.doAction(
            "egypos_car_services.action_workshop_vehicle_oil_guide",
            { additionalContext }
        );
    }

    async openGuideLine(recordId) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "workshop.vehicle.oil.guide",
            res_id: recordId,
            views: [[false, "form"]],
        });
    }

    formatLiters(value) {
        return `${(value || 0).toFixed(1)} L`;
    }
}

registry.category("actions").add("vehicle_oil_guide_dashboard", VehicleOilDashboard);
