# RavenStack — SaaS Revenue & Subscription Analytics

## Project Overview
An end-to-end analytics project exploring SaaS revenue performance, subscription lifecycle, customer retention, product engagement, and support analytics.

## Dataset
RavenStack synthetic SaaS dataset consisting of five interconnected CSV files stored in `data/raw/`:

| Dataset | File | Records |
|---|---|---:|
| Accounts | `ravenstack_accounts.csv` | 500 |
| Subscriptions | `ravenstack_subscriptions.csv` | 5,000 |
| Feature Usage | `ravenstack_feature_usage.csv` | 25,000 |
| Support Tickets | `ravenstack_support_tickets.csv` | 2,000 |
| Churn Events | `ravenstack_churn_events.csv` | 600 |
| **Total** | | **33,100** |

Dataset author: River @ Rivalytics.
Please retain appropriate attribution in project documentation.

## Technology Stack
- Python, Pandas, NumPy
- Matplotlib, Seaborn
- PostgreSQL 17 and SQL
- Microsoft Power BI and DAX
- Git and GitHub

## Project Phases
1. Data Cleaning and Exploratory Data Analysis (Days 1–7)
2. PostgreSQL Database and SQL Analytics (Days 8–13)
3. Power BI Dashboard Development (Days 14–19)
4. Integration, Documentation and Final Presentation (Day 20)

## Repository Structure
- `data/`
  - `raw/`: Original immutable RavenStack CSV datasets
  - `processed/`: Cleaned (`*_cleaned.csv`) and feature-engineered (`*_features.csv`) datasets
- `notebooks/`: Jupyter notebooks for exploratory analysis
- `src/`
  - `profile_data.py`: Automated schema, null, duplicate, and statistical profiling script
  - `integrity_audit.py`: Primary/foreign key, temporal boundary, and business-rule audit script
  - `clean_data.py`: Reproducible data cleaning and standardization pipeline
  - `feature_engineering.py`: Analytical feature derivations, SLA buckets, and account-level rollups
  - `eda_revenue.py`: Customer mix, plan tier, seat, MRR/ARR, and revenue trend EDA script
  - `eda_product_support_churn.py`: Feature adoption, beta usage, support SLA, and churn EDA script
- `sql/`
  - `01_create_schema.sql`: PostgreSQL schema, constraints, foreign keys, and indexes
  - `02_load_data.sql`: Reproducible `\copy` bulk loader with staging table for all 5 engineered CSVs
  - `03_validation_queries.sql`: Post-load row count, PK/FK, null, and Python KPI reconciliation queries
  - `04_sql_foundations_joins.sql`: Core multi-table joins, grouped KPIs, and fan-out-safe `v_account_360` view
  - `05_advanced_sql_cohorts.sql`: CTEs, window functions (MoM growth, rolling averages, industry rankings), quarterly cohort retention, and `v_account_health_segments` view
- `powerbi/`: Power BI project files
- `docs/`
  - `data_quality_log.md`: Dataset profiling metrics and initial quality audit
  - `integrity_audit_report.md`: Cross-table integrity audit and documented cleaning exceptions
  - `cleaning_summary.md`: Transformation rules and cleaned dataset reconciliation
  - `feature_engineering_definitions.md`: Analytical feature definitions and transformation catalog
  - `eda_revenue_insights.md`: Quantitative customer, subscription, and revenue EDA findings
  - `eda_product_support_churn_insights.md`: Product usage, support SLA, churn analysis, and SQL hypotheses
  - `database_erd.md`: PostgreSQL Entity-Relationship Diagram and grain documentation
- `reports/`
  - `figures/`: Generated EDA visualizations

## Key Verified Benchmarks (Python & PostgreSQL)
- **Total Records Loaded:** 33,100 across 5 normalized tables (0 PK duplicates, 0 orphan FKs)
- **Active Paid Subscriptions:** 3,814 (`active_trial`: 700, `churned`: 486)
- **Active Paid MRR:** $10,159,608.00
- **Active Paid ARR:** $121,915,296.00
- **Top Plan Tier (MRR):** Enterprise ($7,546,876 / 74.3% of active paid MRR)
- **Top Industry (MRR):** Fintech ($2,416,050 across 112 accounts)
- **Top Market Segment (MRR):** US + organic ($1,500,914 across 69 accounts)
- **Top Churn Reason:** `features` (114 events, $1,905.90 refunds)

## Project Status
**Current Stage:** Day 11 — Advanced SQL, Window Functions & Cohort Analysis (`member-1/data-eda`)

### Progress Log
- **Day 1:** Repository setup, branch architecture, and dataset understanding.
- **Day 2:** Added raw RavenStack CSVs to `data/raw/`, built reproducible profiling script (`src/profile_data.py`), and generated initial schema, cardinality, and null audit in `docs/data_quality_log.md`.
- **Day 3:** Built `src/integrity_audit.py` and generated `docs/integrity_audit_report.md` validating PKs/FKs, date logic, financial formulas, and cross-table churn alignment, documenting 5 key exceptions for Day 4 cleaning.
- **Day 4:** Built `src/clean_data.py` to standardize types, dates, categories, missing values, and surrogate keys, exporting cleaned tables to `data/processed/` and documenting rules in `docs/cleaning_summary.md`.
- **Day 5:** Built `src/feature_engineering.py` to create subscription status/duration, revenue per seat, usage error rates, support SLA buckets, churn classifications, and account-grain rollups in `data/processed/*_features.csv` and `docs/feature_engineering_definitions.md`.
- **Day 6:** Completed customer, subscription, and revenue EDA (`src/eda_revenue.py`), generating distribution/trend visualizations in `reports/figures/` and revenue insights in `docs/eda_revenue_insights.md`.
- **Day 7:** Completed feature usage, beta telemetry, support SLA, and churn/reactivation EDA (`src/eda_product_support_churn.py`), documenting quantitative findings and SQL hypotheses in `docs/eda_product_support_churn_insights.md`.
- **Day 8:** Designed PostgreSQL schema (`sql/01_create_schema.sql`) with PK/FK constraints, CHECK rules, indexes, and Mermaid ERD (`docs/database_erd.md`).
- **Day 9:** Loaded all 5 engineered CSVs into PostgreSQL 17 (`sql/02_load_data.sql`) using a temp staging table for `support_tickets` boolean casting and explicit column mapping; verified 100% row count, PK/FK, null, and Day 6 MRR/ARR benchmark reconciliation (`sql/03_validation_queries.sql`).
- **Day 10:** Built core multi-table joins, grouped KPI summaries, and the fan-out-safe `v_account_360` view (`sql/04_sql_foundations_joins.sql`), verified at exact 500-account grain ($10,159,608 MRR / $121,915,296 ARR).
- **Day 11:** Built advanced analytical SQL (`sql/05_advanced_sql_cohorts.sql`) covering MoM MRR growth (`LAG`), cumulative MRR, top-3 industry rankings (`DENSE_RANK`), quarterly signup cohort retention, 3-month rolling churn averages, and the `v_account_health_segments` view.