# Portal Order Approval Workflow

**Automated B2B Order Management & Approval System**

This repository houses a local workflow tool designed to bridge our WooCommerce B2B store with Monday.com. By leveraging Google Antigravity and the Model Context Protocol (MCP), this tool automates the ingestion, approval, and status synchronization of high-value orders, specifically targeting our National Storage client base.

---

## 🚀 Project Overview

The **Portal Order Approval Workflow** is a local utility that acts as an orchestration layer between our e-commerce platform and our project management OS. Its primary goal is to enforce business logic—such as approval thresholds for large orders—without manual intervention.

**Key Integrations:**

* **Source:** WooCommerce B2B Store (colorcentral.colorcorp.com.au)
* **Destination:** Monday.com
* **Orchestration:** Python Automation (Requests, Pandas, WeasyPrint)

## 📁 Repository Structure

```
franchise-order-automation/
├── data/                  # Static data files (e.g., store mappings)
├── samples/               # Sample order data for testing
│   ├── woocommerce_raw/   # Raw JSON from WooCommerce
│   ├── flattened_orders/  # Flattened/Normalized JSON
├── src/                   # Source code
│   ├── integrations/      # API clients (Woo, Monday, Email)
│   ├── workflows/         # Core workflow logic
│   ├── pdf/               # PDF generation templates & logic
│   └── utils/             # Helper utilities
├── tests/                 # Unit and integration tests
├── .env.example           # Environment variable template
├── requirements.txt       # Python dependencies
└── PRD.md                 # Product Requirements Document
```

## 🛠 Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd Portal-Order-Approval-Workflow
   ```

2. **Set up Python Environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Environment:**
   Copy `.env.example` to `.env` and fill in your API keys:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

## 🧪 Running Tests

To run the test suite:
```bash
pytest
```

## 📜 Workflow Implementation Plan

See [Implementation Plan](implementation_plan.md) for details on the progress.

---
**Note:** This project follows strict development rules outlined in `PRD.md`. All logic must be tested locally with sample data before deployment.
