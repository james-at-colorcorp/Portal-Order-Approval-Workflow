# MVP Implementation Plan - Franchise Order Automation

- [x] **Step 1: Project Scaffold**
  - [x] Initialize repository (Verify .git exists)
  - [x] Create folder structure
    - [x] `data/`
    - [x] `samples/woocommerce_raw/`
    - [x] `samples/flattened_orders/`
    - [x] `src/integrations/`
    - [x] `src/workflows/`
    - [x] `src/pdf/templates/`
    - [x] `src/utils/`
    - [x] `tests/`
  - [x] Setup Python virtual environment
  - [x] Install base dependencies (`requests`, `pandas`, `python-dotenv`, `weasyprint`)
  - [x] Create `.env` file (template)
  - [x] Update/Verify README
  - [ ] **Checkpoint**: User confirms repo structure and environment ready.

- [x] **Step 2: Import 10 WooCommerce Orders + Data Flattening**
  - [x] Export 10 real WooCommerce orders via API (Found 10 recently processed orders)
  - [x] Store raw JSON in `/samples/woocommerce_raw/`
  - [x] Implement flattening script (`src/utils/flatten.py`)
    - [x] Use NUMBER field as order ID
    - [x] Ignore prefixed order numbers (CC- stripped)
    - [x] Normalize Phone numbers and Times
    - [x] Extract Billing, Shipping, Store number, Products, Variable product values
  - [x] Output flattened orders to `/samples/flattened_orders/`
  - [ ] **Checkpoint**: User reviews flattened JSON output.

- [ ] **Step 3: Monday Board Column Setup**
  - [ ] Use existing board in "The Lab" workgroup
  - [ ] Add required WooCommerce columns
  - [ ] Ensure one row per ORDER
  - [ ] **Checkpoint**: User confirms board readiness.

- [x] **Step 4: WooCommerce → Monday Sync**
  - [x] Implement Monday client (`src/integrations/monday.py`)
  - [x] Implement Woo client (`src/integrations/woocommerce.py`)
  - [x] Create ingestion workflow (`src/workflows/ingest_order.py`)
    - [x] Use `SKU_Name` sub-item naming convention
    - [x] Map product variables to 8 dedicated column pairs
  - [x] Test: Prompt order NUMBER -> Pull -> Insert
  - [x] Ensure Idempotency
  - [x] **Checkpoint**: User confirms order appears correctly in Monday.

- [ ] **Step 5: PDF Order Summary Generation**
  - [ ] Create PDF generator (`src/pdf/generator.py`)
  - [ ] Layout: Header, Metadata, Product table, Images
  - [ ] **Checkpoint**: User reviews PDF locally.

- [ ] **Step 6: Attach PDF to Monday**
  - [ ] Internal Logic to upload PDF to Monday
  - [ ] **Checkpoint**: User confirms PDF attached.

- [ ] **Step 7: Approval Workflow**
  - [ ] Implement Email Logic (`src/integrations/email.py`)
  - [ ] Implement Approval Workflow (`src/workflows/approvals.py`)
  - [ ] Handle "Approve" (Update Monday)
  - [ ] Handle "Request Changes" (Monday Form -> Comment -> Status Change)
  - [ ] Handle Value > $1000 Logic
  - [ ] **Checkpoint**: User tests approval + change request.

- [ ] **Step 8: Operations Manager Notification**
  - [ ] Implement Ops Manager mapping
  - [ ] Send email to Ops Manager with PDF
  - [ ] **Checkpoint**: User confirms Ops email received.

- [ ] **Step 9: Nagbot Automation**
  - [ ] Implement Nagbot (`src/workflows/nagbot.py`)
  - [ ] Daily cron logic (find >3 days old)
  - [ ] **Checkpoint**: User reviews reminder emails.
