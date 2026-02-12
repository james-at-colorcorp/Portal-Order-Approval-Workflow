
# PRD.md

# Franchise Order Automation — MVP Product Requirements Document

## 1. Overview

### Purpose

This project builds an automated workflow that:

- Imports WooCommerce orders
- Normalizes and flattens order data
- Syncs each order into Monday.com (1 line per ORDER, not per product)
- Generates a PDF Order Summary
- Attaches the PDF to Monday
- Initiates an approval workflow via email
- Handles approval or change requests
- Notifies Operations Managers
- Runs nag-bot reminders for stalled approvals

The goal is to remove manual handling of franchise signage orders while keeping all operational activity inside Monday.com.

This MVP explicitly excludes dashboards, reporting platforms, and artwork automation.

All reporting will be done inside Monday during MVP.

---

### System Philosophy

- Monday.com is the system of record
- Orders are processed locally first
- Modal is introduced ONLY after local scripts are fully working
- No third datastore is used
- No UI is built
- Email drives approvals
- Managers never touch Monday directly

---

### Development Rules

1. ALL Python and JS logic must be developed and tested locally first.
2. WooCommerce orders must be imported from saved JSON samples during development.
3. Only after local success may logic be moved to Modal.
4. Each major milestone requires user approval before proceeding.
5. Agent must pause at approval checkpoints and request confirmation.

---

### Mandatory Approval Gates

Agent MUST request approval after:

- Data flattening implementation
- Monday sync working
- PDF generation working
- Approval email flow working
- Nagbot cron working

No silent progression.

---

## 2. MVP Workflow Overview

1. WooCommerce order imported (locally during dev)
2. Order data flattened and normalized
3. Order pushed to Monday (1 row = 1 order)
4. PDF Order Summary generated
5. PDF attached to Monday item
6. Approval email sent to Regional Manager
7. Manager clicks Approve or Request Changes
8. Approval updates Monday
9. If >$1000 → State Manager approval required
10. Ops Manager notified
11. Nagbot checks for stalled approvals and emails reminders

---

## 3. Step-by-Step MVP Development Plan

---

### STEP 1 — Project Scaffold

#### Objective:
Create a clean working environment.

#### Tasks:

- Initialize repository
- Create folder structure (see section 4)
- Setup Python virtual environment
- Install base dependencies:
  - requests
  - pandas
  - python-dotenv
  - weasyprint (or equivalent)
- Create .env file (not committed)
- Create README

Checkpoint:
User confirms repo structure and environment ready.

---

### STEP 2 — Import 10 WooCommerce Orders + Data Flattening

#### Objective:
Normalize WooCommerce orders into a clean internal structure.

#### Tasks:

1. Export 10 real WooCommerce orders via API
2. Store raw JSON in:

```

/samples/woocommerce_raw/

```

3. Implement flattening script:

- Use NUMBER field as order ID
- Ignore prefixed order numbers (cc-*)
- Normalize:

  - Phone numbers → E164 or consistent format
  - Times → ISO format

4. Extract:

- Billing
- Shipping
- Store number
- Products
- Variable product values

Variable products MUST be processed so:

- Variable attributes are explicit
- Values can be reused later for proofs/invoices

Output flattened orders to:

```

/samples/flattened_orders/

```

Checkpoint:
User reviews flattened JSON output.

---

### STEP 3 — Monday Board Column Setup

#### Objective:
Prepare Monday board.

#### Tasks:

- Use existing board in "The Lab" workgroup
- Do NOT remove existing columns
- Add required WooCommerce columns
- Ensure:

Each row = ONE ORDER

Monday MCP is already installed.

Checkpoint:
User confirms board readiness.

---

### STEP 4 — WooCommerce → Monday Sync

#### Objective:
Push orders into Monday.

#### Tasks:

- Implement Monday client
- Implement Woo client
- For testing:

Prompt user for order NUMBER
Pull via Woo API
Insert into Monday

Must support:

- Idempotency (same order does not duplicate)
- Updates overwrite existing rows

Checkpoint:
User confirms order appears correctly in Monday.

---

### STEP 5 — PDF Order Summary Generation

#### Objective:
Generate Order Summary PDF.

#### Tasks:

Create PDF containing:

- Order details
- Store info
- Item table
- Image previews per item

Image URLs:

```

aCommonUrl/{sku}.jpg

```

Layout:

- Header
- Order metadata
- Product table with thumbnails

Checkpoint:
User reviews PDF locally.

---

### STEP 6 — Attach PDF to Monday

#### Objective:
Attach generated PDF to corresponding Monday order.

#### Tasks:

- Upload PDF to Monday file column
- Confirm visible on order row

Checkpoint:
User confirms PDF attached.

---

### STEP 7 — Approval Workflow

#### Objective:
Implement email approval process.

#### Tasks:

1. New orders get:

APPROVAL REQUIRED

2. Send approval email:

- Approve button
- Request Changes link

Approve:
- Updates Monday status

Request Changes:
- Opens Monday Form
- Order number passed via URL
- Submission becomes comment on order
- Status becomes CHANGES REQUESTED

Approved orders:

If total > $1000:
→ STATE MANAGER APPROVAL REQUIRED

Else:
→ APPROVED

Changed orders stop flow for now.

Checkpoint:
User tests approval + change request.

---

### STEP 8 — Operations Manager Notification

#### Objective:
Notify Ops Managers.

#### Tasks:

- Ops Manager mapping via Google Sheet (or CSV)
  StoreNumber → Ops Email

- After approval:
Send email to Ops Manager including:

- Order details
- Attached PDF

Checkpoint:
User confirms Ops email received.

---

### STEP 9 — Nagbot Automation

#### Objective:
Chase stalled approvals.

#### Tasks:

- Daily cron:
Find approvals >3 working days old
Send digest email to managers

- Highlight overdue orders

Templates:

- Approval reminder
- Escalation (later)

Checkpoint:
User reviews reminder emails.

---

## MVP COMPLETE

Reporting will remain inside Monday until system is proven stable.

---

## 4. Suggested Repository Tree

```

franchise-order-automation/
│
├── README.md
├── PRD.md
├── .env.example
│
├── data/
│   └── products.csv
│
├── samples/
│   ├── woocommerce_raw/
│   ├── flattened_orders/
│
├── src/
│   ├── main.py
│   ├── config.py
│   │
│   ├── integrations/
│   │   ├── woocommerce.py
│   │   ├── monday.py
│   │   └── email.py
│   │
│   ├── workflows/
│   │   ├── ingest_order.py
│   │   ├── approvals.py
│   │   ├── nagbot.py
│   │   └── ops_notify.py
│   │
│   ├── pdf/
│   │   ├── generator.py
│   │   └── templates/
│   │
│   └── utils/
│       ├── flatten.py
│       ├── time.py
│       └── phone.py
│
└── tests/
├── test_flattening.py
├── test_monday_sync.py
├── test_pdf.py
└── test_approvals.py

```

