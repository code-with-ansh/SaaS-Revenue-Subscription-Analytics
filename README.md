# RavenStack — SaaS Revenue & Subscription Analytics

## Project Overview
An end-to-end analytics project exploring SaaS revenue performance,
subscription lifecycle, customer retention, product engagement and support analytics.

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
- PostgreSQL and SQL
- Microsoft Power BI and DAX
- Git and GitHub

## Project Phases
1. Data Cleaning and Exploratory Data Analysis
2. PostgreSQL Database and SQL Analytics
3. Power BI Dashboard Development
4. Integration, Documentation and Final Presentation

## Repository Structure
- `data/`
  - `raw/`: Original immutable RavenStack CSV datasets
  - `processed/`: Cleaned and feature-engineered datasets (upcoming)
- `notebooks/`: Jupyter notebooks for exploratory analysis
- `src/`
  - `profile_data.py`: Automated schema, null, duplicate, and statistical profiling script
  - `integrity_audit.py`: Primary/foreign key, temporal boundary, and business-rule audit script
- `sql/`: Database schema and analytical queries
- `powerbi/`: Power BI project files
- `docs/`
  - `data_quality_log.md`: Dataset profiling metrics and initial quality audit
  - `integrity_audit_report.md`: Cross-table integrity audit and documented cleaning exceptions
- `reports/`: Findings and final report

## Project Status
**Current Stage:** Day 3 — Integrity and Consistency Audit (`member-1/data-eda`)

### Progress Log
- **Day 1:** Repository setup, branch architecture (`main` + 5 contributor branches), and dataset understanding.
- **Day 2:** Added raw RavenStack CSVs to `data/raw/`, built reproducible profiling script (`src/profile_data.py`), and generated initial schema, cardinality, and null audit in `docs/data_quality_log.md`.
- **Day 3:** Built `src/integrity_audit.py` and generated `docs/integrity_audit_report.md` validating PKs/FKs, date logic, financial formulas, and cross-table churn alignment, documenting 5 key exceptions for Day 4 cleaning.