# RavenStack Feature Engineering & Analytical Transformations

Generated automatically by `src/feature_engineering.py` on **Day 5** of the execution schedule.
- **Observation Cutoff Date:** `2024-12-31` (maximum activity date across all 5 tables).

## Engineered Dataset Summary
| Table | Output File | Rows | Total Columns | New Engineered Columns |
| :--- | :--- | :---: | :---: | :---: |
| `accounts` | `data/processed/accounts_features.csv` | 500 | 30 | +20 |
| `subscriptions` | `data/processed/subscriptions_features.csv` | 5,000 | 21 | +7 |
| `feature_usage` | `data/processed/feature_usage_features.csv` | 25,000 | 16 | +6 |
| `support_tickets` | `data/processed/support_tickets_features.csv` | 2,000 | 15 | +5 |
| `churn_events` | `data/processed/churn_events_features.csv` | 600 | 15 | +5 |

## Analytical Feature Definitions

### 1. `subscriptions_features.csv`
- `effective_status`: Combines `churn_flag` and `is_trial` into `active_paid`, `active_trial`, `churned_paid`, or `churned_trial`.
- `subscription_duration_days`: Elapsed days from `start_date` to `end_date` (or `2024-12-31` if still active).
- `is_censored_duration`: `True` when `end_date` is null (right-censored active subscription).
- `mrr_per_seat`: `mrr_amount / seats` (`0.0` for `$0` trial subscriptions).
- `plan_change_type`: Resolves overlapping upgrade/downgrade flags into `upgrade_only`, `downgrade_only`, `both_upgrade_and_downgrade`, or `none`.
- `start_month` / `start_quarter`: ISO year-month and year-quarter cohorts from `start_date`.

### 2. `feature_usage_features.csv`
- `avg_secs_per_use`: `usage_duration_secs / usage_count` (`0.0` when `usage_count == 0`).
- `error_rate`: `error_count / usage_count` (`0.0` when `usage_count == 0`).
- `has_error`: Boolean flag (`error_count > 0`).
- `account_id`: Denormalized foreign key mapped via `subscription_id` for direct account-level rollups.
- `is_within_sub_window`: Flags whether `usage_date` falls within the parent subscription's `[start_date, end_date]` window.
- `usage_month`: ISO year-month from `usage_date`.

### 3. `support_tickets_features.csv`
- `turnaround_hours_calc`: Exact timestamp delta `(closed_at - submitted_at)` in hours.
- `resolution_sla_bucket`: Categorizes `resolution_time_hours` into `<=12h`, `12-24h`, `24-48h`, or `>48h`.
- `first_response_sla_bucket`: Categorizes `first_response_time_minutes` into `<=30m`, `31-60m`, `61-120m`, or `>120m`.
- `is_low_satisfaction`: `True` if `satisfaction_score <= 3.0`, `False` if `> 3.0`, and `NaN` if unrated.
- `submitted_month`: ISO year-month from `submitted_at`.

### 4. `churn_events_features.csv`
- `net_churn_type`: Distinguishes `reactivation` (`is_reactivation = True`) from `churn_loss` (`is_reactivation = False`).
- `has_refund`: Boolean flag (`refund_amount_usd > 0`).
- `preceding_change_type`: Categorizes preceding upgrade/downgrade flags into `upgrade_only`, `downgrade_only`, `both_upgrade_and_downgrade`, or `none`.
- `churn_month` / `churn_quarter`: ISO year-month and year-quarter from `churn_date`.

### 5. `accounts_features.csv`
- `account_tenure_days` & `tenure_cohort`: Days since `signup_date` as of `2024-12-31`, bucketed into `<6m`, `6-12m`, `12-18m`, and `18m+`.
- `signup_month` / `signup_quarter`: Acquisition cohort periods.
- Account-grain rollups: `total_subscriptions`, `active_subscriptions`, `churned_subscriptions`, `active_mrr_total`, `active_arr_total`, `total_usage_records`, `total_usage_count`, `total_error_count`, `total_tickets`, `escalated_tickets`, `avg_resolution_hours`, `avg_satisfaction_score`, `total_churn_records`, `churn_loss_events`, `reactivation_events`, and `total_refund_usd`.