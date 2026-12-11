# RavenStack Data Cleaning & Standardisation Summary

Generated automatically by `src/clean_data.py` on **Day 4** of the execution schedule.

## Output Reconciliation Table
| Table | Output File | Raw Rows | Cleaned Rows | Columns | Primary Key Unique |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `accounts` | `data/processed/accounts_cleaned.csv` | 500 | 500 | 10 | PASS |
| `subscriptions` | `data/processed/subscriptions_cleaned.csv` | 5,000 | 5,000 | 14 | PASS |
| `feature_usage` | `data/processed/feature_usage_cleaned.csv` | 25,000 | 25,000 | 10 | PASS |
| `support_tickets` | `data/processed/support_tickets_cleaned.csv` | 2,000 | 2,000 | 10 | PASS |
| `churn_events` | `data/processed/churn_events_cleaned.csv` | 600 | 600 | 10 | PASS |

## Standardisation & Cleaning Rules Applied
1. **Schema & Casing:** Enforced `snake_case` column names; normalized categorical text (`industry`, `plan_tier`, `referral_source`, `billing_frequency`, `priority`, `reason_code`, `feedback_text`) to lowercase and `country` to uppercase ISO codes.
2. **Date & Timestamp Formatting:** Standardized all dates to `YYYY-MM-DD` and ticket timestamps (`submitted_at`, `closed_at`) to `YYYY-MM-DD HH:MM:SS`.
3. **Surrogate Primary Key (`feature_usage`):** Resolved the 21 duplicate `raw_usage_id` hash collisions by generating a unique sequential key `usage_pk` (`U-00001`..`U-25000`) while retaining `raw_usage_id` and `is_duplicate_raw_usage_id`.
4. **Transparent Null Treatment:**
   - `subscriptions.end_date` (4,514 nulls): Retained as `NULL` for active/non-churned subscriptions.
   - `support_tickets.satisfaction_score` (825 nulls): Retained as `NULL` (unimputed) alongside `has_satisfaction_score`.
   - `churn_events.feedback_text` (148 nulls): Standardized to `'no_feedback_provided'` alongside `has_feedback_text`.