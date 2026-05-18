/** @odoo-module **/

/**
 * Expense Tracker — OWL Dashboard Component
 *
 * OWL (Odoo Web Library) is Odoo's own reactive frontend framework.
 * It's similar to Vue 3 in concept: components have reactive state,
 * lifecycle hooks, and template-driven rendering.
 *
 * Key OWL concepts demonstrated here:
 *  - Component class extending owl.Component
 *  - useState() for reactive state
 *  - onMounted() lifecycle hook
 *  - this.env.services for accessing Odoo's service layer
 *  - registry.category("actions").add() to register a client action
 */

import { Component, useState, onMounted } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

const MONTH_NAMES = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
];

export class ExpenseDashboard extends Component {
    static template = "expense_tracker.Dashboard";

    setup() {
        // useService gives access to Odoo's built-in services
        this.rpc = useService("rpc");
        this.action = useService("action");

        // useState creates reactive state — any change triggers re-render
        this.state = useState({
            loading: true,
            error: null,
            data: {
                state_counts: {},
                state_amounts: {},
                monthly_data: [],
                category_data: [],
                dept_data: [],
            },
        });

        // onMounted runs after the component is added to the DOM
        onMounted(() => this.loadData());
    }

    /**
     * Fetches dashboard data from our Python controller via JSON-RPC.
     * Odoo uses JSON-RPC under the hood for all backend communication.
     */
    async loadData() {
        this.state.loading = true;
        this.state.error = null;
        try {
            const data = await this.rpc("/expense_tracker/dashboard_data", {});
            this.state.data = data;
        } catch (err) {
            this.state.error = err.message || "Unknown error";
        } finally {
            this.state.loading = false;
        }
    }

    // -------------------------------------------------------------------------
    // Computed helpers used in the template
    // -------------------------------------------------------------------------

    /**
     * Build the array of KPI cards from raw state data.
     * Returns an array so the template can loop over them with t-foreach.
     */
    get kpiCards() {
        const { state_counts, state_amounts } = this.state.data;
        return [
            {
                label: "Pending Approval",
                value: state_counts.submitted || 0,
                amount: state_amounts.submitted || 0,
                colorClass: "o_kpi_warning",
            },
            {
                label: "Approved",
                value: state_counts.approved || 0,
                amount: state_amounts.approved || 0,
                colorClass: "o_kpi_success",
            },
            {
                label: "Paid",
                value: state_counts.paid || 0,
                amount: state_amounts.paid || 0,
                colorClass: "o_kpi_info",
            },
            {
                label: "Rejected",
                value: state_counts.rejected || 0,
                amount: state_amounts.rejected || 0,
                colorClass: "o_kpi_danger",
            },
        ];
    }

    /**
     * Calculates bar height as a percentage of the max monthly total.
     * Used to render the bar chart purely in CSS/HTML (no external library).
     */
    getBarHeight(amount) {
        const max = Math.max(
            ...this.state.data.monthly_data.map((m) => m.total),
            1
        );
        return Math.round((amount / max) * 100);
    }

    /**
     * Calculates category bar width as a percentage of the top category.
     */
    getCategoryWidth(amount) {
        const max = Math.max(
            ...this.state.data.category_data.map((c) => c.total),
            1
        );
        return Math.round((amount / max) * 100);
    }

    formatAmount(amount) {
        return (amount || 0).toLocaleString("en-EU", {
            minimumFractionDigits: 0,
            maximumFractionDigits: 0,
        });
    }

    monthLabel(monthNumber) {
        return MONTH_NAMES[monthNumber] || "";
    }

    // -------------------------------------------------------------------------
    // Action handlers
    // -------------------------------------------------------------------------

    newExpense() {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "expense.claim",
            views: [[false, "form"]],
            target: "current",
        });
    }

    viewPending() {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "expense.claim",
            views: [[false, "list"], [false, "form"]],
            domain: [["state", "=", "submitted"]],
            name: "Pending Expenses",
            target: "current",
        });
    }
}

// Register the component as a client action so Odoo knows how to render it
// when the action_expense_dashboard client action is triggered
registry.category("actions").add("expense_tracker.Dashboard", ExpenseDashboard);
