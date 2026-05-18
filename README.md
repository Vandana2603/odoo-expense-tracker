# Smart Expense Tracker — Custom Odoo 17 Module

A production-style custom Odoo module built to demonstrate proficiency with
Odoo's full development stack: Python ORM, XML views, OWL frontend components,
HTTP controllers, and the Odoo module architecture.

---

## What This Module Does

Employees can submit expense claims (travel, meals, equipment, etc.) through a
structured approval workflow. Managers review and approve or reject claims.
Finance marks approved claims as paid. An analytics dashboard shows real-time
spend summaries using a custom OWL component.

**Workflow:**
```
Draft → Submitted → Approved → Paid
                 ↘ Rejected → Draft (employee can fix and resubmit)
```

---

## Odoo Concepts Demonstrated

| Concept | Where |
|---------|-------|
| `models.Model` with ORM fields | `models/expense.py` |
| `_inherit` for mail.thread (chatter + tracking) | `models/expense.py` |
| Computed fields (`@api.depends`) | `expense.py` → `_compute_days_pending` |
| Onchange with user warnings (`@api.onchange`) | `expense.py` → `_onchange_amount` |
| ORM override (`create`, `write`) | `expense.py` → `create()` |
| `@api.constrains` for validation | `expense.py` |
| Many2one / One2many relationships | `expense.py` ↔ `expense_category.py` |
| State machine via Selection field + button actions | Views + model methods |
| XML form/list/kanban/search views | `views/expense_views.xml` |
| Record rules (row-level security) | `security/expense_security.xml` |
| HTTP Controller returning JSON | `controllers/expense_controller.py` |
| OWL Component (`useState`, `onMounted`, `useService`) | `static/src/js/expense_dashboard.js` |
| OWL Template with `t-foreach`, `t-if`, `t-on-click` | `static/src/xml/expense_dashboard.xml` |
| Client action registered to `actions` registry | `expense_dashboard.js` |
| Seed data via `<data noupdate="1">` | `data/expense_category_data.xml` |
| `ir.sequence` for auto-reference generation | `data/expense_category_data.xml` |

---

## Project Structure

```
expense_tracker/
├── __manifest__.py              # Module metadata, dependencies, asset registration
├── __init__.py
│
├── models/
│   ├── expense.py               # Core ExpenseClaim model — ORM, workflow, validation
│   └── expense_category.py      # Category model with computed count field
│
├── controllers/
│   └── expense_controller.py    # JSON endpoint for dashboard analytics
│
├── views/
│   ├── expense_views.xml        # Form, list, kanban, search views + actions
│   ├── expense_dashboard_views.xml  # Client action pointing to OWL component
│   └── expense_menu.xml         # App menu hierarchy
│
├── security/
│   ├── ir.model.access.csv      # Model-level CRUD permissions
│   └── expense_security.xml     # Row-level record rules
│
├── data/
│   └── expense_category_data.xml   # Seed categories + ir.sequence
│
└── static/src/
    ├── js/expense_dashboard.js  # OWL component (reactive state, RPC, actions)
    ├── xml/expense_dashboard.xml  # OWL template (t-foreach, t-if, event handlers)
    └── css/expense_dashboard.css  # Dashboard styles
```

---

## Running Locally (Windows — Docker)

### Prerequisites
- [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/) installed and running

### Steps

**1. Clone or download this repository**
```
git clone https://github.com/your-username/odoo-expense-tracker
cd odoo-expense-tracker
```

**2. Start Odoo + PostgreSQL**
```
docker-compose up --build
```
Wait ~60 seconds for Odoo to start. You'll see:
```
odoo  | HTTP service (werkzeug) running on 0.0.0.0:8069
```

**3. Open in browser**
```
http://localhost:8069
```

**4. Create a new database**
- Click "Create Database"
- Set master password: `admin`
- Database name: `expense_dev`
- Language: English
- Admin password: `admin`

**5. Install the module**
- Go to Settings → Activate Developer Mode (add `?debug=1` to the URL)
- Go to Apps → search "Expense Tracker" → Install

**6. Use the app**
- Click the "Expenses" icon in the app switcher
- Create expense claims, submit them, approve as admin

---

## Key Design Decisions

**Why `mail.thread` mixin?**
Inheriting from `mail.thread` adds a full conversation thread (chatter) to each
expense record automatically — including email notifications, log notes, and
field change tracking. This is standard practice for any workflow-driven model
in Odoo.

**Why a custom OWL dashboard instead of a standard list view?**
Odoo's standard views are perfect for CRUD. But dashboards with real-time
aggregated data across multiple models are better served by a custom OWL
client action that calls a JSON endpoint and renders the data reactively.

**Why row-level record rules?**
Model-level access (the CSV file) controls who can perform CRUD. But record
rules (domain filters) are needed to ensure employees only see their own data —
a critical security pattern in multi-user business applications.

---

## Author

**Vandana K H**
- GitHub: https://github.com/vandana
- Email: vandanashetty234@gmail.com
