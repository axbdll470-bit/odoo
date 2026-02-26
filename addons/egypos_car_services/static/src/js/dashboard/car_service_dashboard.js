/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { formatCurrency } from "@web/core/currency";

const { DateTime } = luxon;

export class CarServiceDashboard extends Component {
    static template = "egypos_car_services.CarServiceDashboard";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");

        this.defaultLayout = [
            { id: 'total_services', col: 'col-md-3' },
            { id: 'total_revenue', col: 'col-md-3' },
            { id: 'avg_service_value', col: 'col-md-3' },
            { id: 'unique_customers', col: 'col-md-3' },

            { id: 'completed_services', col: 'col-md-3' },
            { id: 'in_progress_services', col: 'col-md-3' },
            { id: 'revenue_breakdown', col: 'col-md-6' },

            { id: 'service_type_breakdown', col: 'col-md-6' },
            { id: 'top_products', col: 'col-md-6' },

            { id: 'top_customers', col: 'col-md-6' },
            { id: 'recent_services', col: 'col-md-6' },

            { id: 'technician_performance', col: 'col-12' },
        ];

        const savedLayout = localStorage.getItem('car_service_dashboard_layout');
        const savedExpanded = localStorage.getItem('car_service_dashboard_expanded');

        this.state = useState({
            layout: savedLayout ? JSON.parse(savedLayout) : this.defaultLayout,
            expanded: savedExpanded ? JSON.parse(savedExpanded) : {},
            data: {
                kpis: {
                    total_services: { value: 0, growth: 0 },
                    total_revenue: { value: 0, growth: 0 },
                    avg_service_value: { value: 0, growth: 0 },
                    unique_customers: { value: 0, growth: 0 },
                    completed_services: { value: 0, growth: 0 },
                    in_progress_services: { value: 0 },
                    revenue_breakdown: { labor: 0, parts: 0, service: 0 }
                },
                service_by_state: [],

                top_products: [],
                top_customers: [],
                service_type_breakdown: [],
                technician_performance: [],
                recent_services: [],
                vehicle_brand_stats: []
            },
            loading: true,
            dateFrom: DateTime.now().startOf('month').toISODate(),
            dateTo: DateTime.now().toISODate(),
        });

        onWillStart(async () => {
            await this.loadDashboardData();
        });
    }

    isExpanded(itemId) {
        return this.state.expanded[itemId] !== false;
    }

    toggleCard(itemId) {
        if (this.state.expanded[itemId] === undefined) {
            this.state.expanded[itemId] = false;
        } else {
            this.state.expanded[itemId] = !this.state.expanded[itemId];
        }
        localStorage.setItem('car_service_dashboard_expanded', JSON.stringify(this.state.expanded));
    }

    onDragStart(ev, itemId) {
        ev.dataTransfer.setData("text/plain", itemId);
        ev.dataTransfer.effectAllowed = "move";
    }

    onDragOver(ev) {
        ev.preventDefault();
        ev.dataTransfer.dropEffect = "move";
    }

    onDrop(ev, targetItemId) {
        ev.preventDefault();
        const draggedItemId = ev.dataTransfer.getData("text/plain");
        if (draggedItemId === targetItemId) return;

        const layout = [...this.state.layout];
        const draggedIndex = layout.findIndex(item => item.id === draggedItemId);
        const targetIndex = layout.findIndex(item => item.id === targetItemId);

        if (draggedIndex >= 0 && targetIndex >= 0) {
            const [draggedItem] = layout.splice(draggedIndex, 1);
            layout.splice(targetIndex, 0, draggedItem);
            this.state.layout = layout;
            this.saveLayout();
        }
    }

    saveLayout() {
        localStorage.setItem('car_service_dashboard_layout', JSON.stringify(this.state.layout));
    }

    resizeCard(itemId, size) {
        const item = this.state.layout.find(i => i.id === itemId);
        if (item) {
            item.col = size;
            this.saveLayout();
        }
    }

    onResizeStart(ev, itemId) {
        ev.preventDefault();
        ev.stopPropagation();

        const cardElement = ev.target.closest('.card').parentElement;
        const startWidth = cardElement.offsetWidth;
        const startX = ev.clientX;
        const containerWidth = cardElement.parentElement.offsetWidth;

        this.resizing = {
            itemId,
            startWidth,
            startX,
            containerWidth
        };

        this.onResizeMove = this.onResizeMove.bind(this);
        this.onResizeEnd = this.onResizeEnd.bind(this);

        window.addEventListener('mousemove', this.onResizeMove);
        window.addEventListener('mouseup', this.onResizeEnd);
    }

    onResizeMove(ev) {
        if (!this.resizing) return;

        const deltaX = ev.clientX - this.resizing.startX;
        const newWidth = this.resizing.startWidth + deltaX;
        const percentage = (newWidth / this.resizing.containerWidth) * 100;

        let newColClass = 'col-md-3'; // Default 25%
        if (percentage > 80) newColClass = 'col-12';
        else if (percentage > 55) newColClass = 'col-md-8';
        else if (percentage > 40) newColClass = 'col-md-6';
        else if (percentage > 28) newColClass = 'col-md-4';

        const item = this.state.layout.find(i => i.id === this.resizing.itemId);
        if (item && item.col !== newColClass) {
            item.col = newColClass;
        }
    }

    onResizeEnd() {
        if (this.resizing) {
            this.saveLayout();
            this.resizing = null;
            window.removeEventListener('mousemove', this.onResizeMove);
            window.removeEventListener('mouseup', this.onResizeEnd);
        }
    }

    resetLayout() {
        this.state.layout = this.defaultLayout;
        this.saveLayout();
    }

    async loadDashboardData() {
        this.state.loading = true;
        try {
            const data = await this.orm.call(
                "car.service.dashboard",
                "get_dashboard_data",
                [],
                {
                    date_from: this.state.dateFrom,
                    date_to: this.state.dateTo,
                }
            );
            if (data) {
                this.state.data = data;
            }
        } catch (error) {
            console.error("Error loading dashboard data:", error);
            // Keep default data structure on error
        } finally {
            this.state.loading = false;
        }
    }

    async onDateChange() {
        await this.loadDashboardData();
    }

    formatCurrency(value) {
        // Use the company's currency formatting
        return formatCurrency(value);
    }

    formatPercentage(value) {
        return `${value >= 0 ? '+' : ''}${value.toFixed(1)}%`;
    }

    getGrowthClass(growth) {
        if (growth > 0) return 'text-success';
        if (growth < 0) return 'text-danger';
        return 'text-muted';
    }

    getGrowthIcon(growth) {
        if (growth > 0) return 'fa-arrow-up';
        if (growth < 0) return 'fa-arrow-down';
        return 'fa-minus';
    }

    // Navigation actions
    async viewAllServices() {
        this.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Car Services',
            res_model: 'car.service',
            views: [[false, 'list'], [false, 'form']],
            domain: [
                ['service_date', '>=', this.state.dateFrom],
                ['service_date', '<=', this.state.dateTo],
            ],
        });
    }

    async viewInvoices() {
        this.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Invoices',
            res_model: 'account.move',
            views: [[false, 'list'], [false, 'form']],
            domain: [
                ['invoice_date', '>=', this.state.dateFrom],
                ['invoice_date', '<=', this.state.dateTo],
                ['move_type', '=', 'out_invoice'],
                ['service_id', '!=', false],
            ],
        });
    }

    async viewCustomers() {
        this.action.doAction({
            type: 'ir.actions.act_window',
            name: 'Customers',
            res_model: 'res.partner',
            views: [[false, 'list'], [false, 'form']],
            domain: [['customer_rank', '>', 0]],
        });
    }

    async viewService(serviceId) {
        this.action.doAction({
            type: 'ir.actions.act_window',
            res_model: 'car.service',
            res_id: serviceId,
            views: [[false, 'form']],
        });
    }

    async viewCustomer(customerId) {
        this.action.doAction({
            type: 'ir.actions.act_window',
            res_model: 'res.partner',
            res_id: customerId,
            views: [[false, 'form']],
        });
    }

    async viewProduct(productId) {
        this.action.doAction({
            type: 'ir.actions.act_window',
            res_model: 'product.product',
            res_id: productId,
            views: [[false, 'form']],
        });
    }
}

registry.category("actions").add("car_service_dashboard", CarServiceDashboard);
