# Customer Analytics and CLV Modelling

![SQL](https://img.shields.io/badge/SQL-4479A1?style=for-the-badge&logo=postgresql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![SAS](https://img.shields.io/badge/SAS-0077C8?style=for-the-badge&logo=sas&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)

> Retail **Customer Analytics & Lifetime Value (CLV) Modelling** toolkit combining **SQL, Python, Pandas, SAS, and Excel** to quantify purchase behaviour, build RFM customer segments, calculate cohort retention matrices, estimate Customer Lifetime Value, and translate insights into commercial action plans.

---

## Analytics Pipeline Architecture

```mermaid
graph TD
    A["Retail Transaction Logs (Synthetic Demo Data)"] --> B["SQL Aggregation & Purchase Behaviour Mart"]
    A --> C["SAS Customer Scoring Batch"]
    B --> D["RFM Scoring (Recency / Frequency / Monetary)"]
    B --> E["Cohort Retention Matrix"]
    D --> F["Customer Segmentation (Champions to At-Risk)"]
    D --> G["CLV Modelling (Historical & Projected Margin Value)"]
    E --> H["Pandas Analytics & Excel Executive Workbook"]
    F --> H
    G --> H
    C --> H
    H --> I["Business Insights & Retention Playbook"]
```

---

## Core Project Components

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Customer Lifetime Value (CLV) Modelling** | Python, Pandas, SQL | Historical & forward-looking CLV using AOV, purchase frequency, gross margin & churn rate |
| **RFM Analysis** | SQL, SAS, Python | Quintile scoring (1–5) for Recency, Frequency, and Monetary value |
| **Customer Segmentation** | SQL, Python | Rule-based action tiers: `Champions`, `Loyal`, `Potential Loyalists`, `At-Risk`, `Hibernating` |
| **Customer Purchase Behaviour** | SQL, Pandas | Repeat purchase intervals, basket size, category affinity, and monthly cadence |
| **Customer Retention Analysis** | SQL, Python | Acquisition cohort tracking with Month-0 to Month-11 retention percentages |
| **Business Insights & Recommendations** | Excel, Markdown | Segment-specific CRM offers, reactivation triggers, and loyalty budget guidance |

---

## Repository Structure

```text
customer-analytics-and-clv-modelling/
├── sql/
│   ├── 01_rfm_scoring_and_segmentation.sql
│   ├── 02_cohort_retention_analysis.sql
│   └── 03_purchase_behaviour_metrics.sql
├── sas/
│   └── customer_rfm_clv_scoring.sas
├── python/
│   ├── generate_synthetic_transactions.py
│   └── rfm_clv_pipeline.py
├── docs/
│   └── business_insights_and_recommendations.md
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Quick Start (Reproducible Synthetic Demo)

> [!NOTE]
> Transaction records are **synthetic demonstration data** generated locally for portfolio showcase purposes.

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate synthetic retail transactions
python python/generate_synthetic_transactions.py

# 3. Run RFM, Segmentation, Retention & CLV pipeline
python python/rfm_clv_pipeline.py
```

Outputs are exported to `data/processed/` as CSV tables and visual charts ready for Excel PivotTables or BI dashboards.

---

## Author

**Rufyda Jan** — Data Analyst | Banking & Retail Analytics | Machine Learning & Generative AI  
- GitHub: [@rufydaakbar123-lgtm](https://github.com/rufydaakbar123-lgtm)
- LinkedIn: [Rufyda Jan](https://www.linkedin.com/in/rufyda-jan-14793244b)
- Email: [rufydaakbar123@gmail.com](mailto:rufydaakbar123@gmail.com)
