# RavenStack Data Integrity & Consistency Audit

Generated automatically by `src/integrity_audit.py` on **Day 3** of the execution schedule.

## 1. Primary Key Uniqueness Audit
| Table | Primary Key | Total Rows | Unique Keys | Duplicate Keys | Status |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `accounts` | `account_id` | 500 | 500 | 0 | PASS |
| `subscriptions` | `subscription_id` | 5,000 | 5,000 | 0 | PASS |
| `feature_usage` | `usage_id` | 25,000 | 24,979 | 21 | EXCEPTION (21 duplicate IDs) |
| `support_tickets` | `ticket_id` | 2,000 | 2,000 | 0 | PASS |
| `churn_events` | `churn_event_id` | 600 | 600 | 0 | PASS |

### Duplicate `usage_id` Inspection (42 rows across 21 IDs)
Sample conflicting rows sharing the same `usage_id`:

| `usage_id` | `subscription_id` | `usage_date` | `feature_name` | `usage_count` | `usage_duration_secs` | `error_count` |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `U-0c9318` | `S-01b2dc` | `2023-12-11` | `feature_9` | 5 | 1060 | 3 |
| `U-0c9318` | `S-0ffab0` | `2024-01-30` | `feature_11` | 3 | 1614 | 0 |
| `U-13ce5b` | `S-9b623b` | `2023-03-26` | `feature_28` | 10 | 2050 | 1 |
| `U-13ce5b` | `S-8b0950` | `2024-09-10` | `feature_9` | 8 | 824 | 0 |
| `U-2103bb` | `S-7fc49b` | `2023-04-18` | `feature_12` | 9 | 5022 | 1 |
| `U-2103bb` | `S-ae3270` | `2024-01-06` | `feature_3` | 10 | 5510 | 0 |
| `U-25b56c` | `S-810c27` | `2024-10-06` | `feature_20` | 7 | 231 | 0 |
| `U-25b56c` | `S-34253c` | `2023-10-28` | `feature_20` | 6 | 2166 | 1 |
| `U-48a4aa` | `S-93f835` | `2024-08-24` | `feature_39` | 10 | 4770 | 0 |
| `U-48a4aa` | `S-383ac2` | `2023-02-12` | `feature_28` | 14 | 7126 | 0 |

## 2. Foreign Key & Orphan Record Audit
| Child Table | Foreign Key | Parent Table | Total Rows | Orphan Rows | Status |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `subscriptions` | `account_id` | `accounts` | 5,000 | 0 | PASS |
| `feature_usage` | `subscription_id` | `subscriptions` | 25,000 | 0 | PASS |
| `support_tickets` | `account_id` | `accounts` | 2,000 | 0 | PASS |
| `churn_events` | `account_id` | `accounts` | 600 | 0 | PASS |

## 3. Temporal & Date Logic Audit
| Check Description | Violations | Total Checked | Status |
| :--- | :---: | :---: | :---: |
| Subscription `start_date` < Account `signup_date` | 0 | 5,000 | PASS |
| Subscription `end_date` < Subscription `start_date` | 0 | 486 | PASS |
| Feature `usage_date` < Subscription `start_date` | 19,142 | 25,000 | EXCEPTION (19,142) |
| Feature `usage_date` > Subscription `end_date` | 290 | 25,000 | EXCEPTION (290) |
| Ticket `closed_at` < Ticket `submitted_at` | 0 | 2,000 | PASS |
| Ticket `closed_at - submitted_at` differs from `resolution_time_hours` by >24h | 0 | 2,000 | PASS |
| Churn `churn_date` < Account `signup_date` | 0 | 600 | PASS |

## 4. Business Rules & Cross-Table Consistency
| Rule / Cross-Table Check | Violating Rows | Notes |
| :--- | :---: | :--- |
| `arr_amount == mrr_amount * 12` in `subscriptions` | 0 | Verifies annualised normalisation |
| Trial subscription (`is_trial=True`) has `mrr_amount > 0` | 0 | Trials should be $0 MRR |
| Non-trial subscription (`is_trial=False`) has `mrr_amount == 0` | 0 | Checks unexpected $0 paid plans |
| `end_date` presence matches `subscriptions.churn_flag` | 0 | Both had 486 non-null/True in Day 2 |
| Both `upgrade_flag` & `downgrade_flag` True on same subscription | 23 | Checks mutually exclusive flags |
| Both `preceding_upgrade_flag` & `preceding_downgrade_flag` True in `churn_events` | 8 | Checks churn event flags |
| `usage_count == 0` while `usage_duration_secs > 0` | 0 | Checks zero-event duration anomalies |
| Accounts with `accounts.churn_flag=True` missing from `churn_events` | 35 | 110 accounts flagged True |
| Accounts in `churn_events` with `accounts.churn_flag=False` | 277 | Includes reactivated or historical churners |

## 5. Summary of Documented Exceptions for Day 4 Cleaning

1. **Duplicate `usage_id` Hash Collisions (`feature_usage` — 42 rows / 21 IDs):**
   - **Finding:** 21 `usage_id` hex values appear twice across completely distinct subscriptions, dates, and features (not exact row duplicates).
   - **Day 4 Action:** Preserve the original identifier as `raw_usage_id` for auditability and generate a deterministic, guaranteed-unique surrogate primary key (`usage_pk` or `usage_row_id`) so PostgreSQL primary key constraints load cleanly without dropping valid usage telemetry.

2. **Usage Dates Outside Subscription Window (`feature_usage` vs. `subscriptions` — 19,142 pre-start, 290 post-end):**
   - **Finding:** Synthetic usage logs were generated independently across `2023-01-01` to `2024-12-31` rather than strictly bounded by individual `subscription_id` start/end dates (accounts hold an average of 10 subscriptions across the 2-year span).
   - **Day 4 Action:** Do **not** delete these 19,432 records; retain all usage events and add a boolean flag (`is_within_sub_window`) on Day 5 so downstream SQL/Power BI queries can aggregate product engagement at both the `subscription_id` and `account_id` levels transparently.

3. **Co-occurring Upgrade & Downgrade Flags (`subscriptions`: 23 rows; `churn_events`: 8 rows):**
   - **Finding:** A small subset of records have both `upgrade_flag = True` and `downgrade_flag = True` (indicating multiple plan changes within the same subscription lifecycle or preceding window).
   - **Day 4 Action:** Retain both flags as boolean indicators and derive a clear `plan_change_type` classification (`upgrade_only`, `downgrade_only`, `both_upgrade_and_downgrade`, `none`) during Day 5 feature engineering.

4. **Cross-Table Churn Flag Nuance (`accounts.churn_flag` vs. `subscriptions.churn_flag` vs. `churn_events`):**
   - **Finding:** `accounts.churn_flag` marks current account churn status (110 accounts), whereas `churn_events` captures historical churn and reactivation events across 352 accounts (277 of which currently have `accounts.churn_flag = False`), and 35 accounts flagged `True` on `accounts` have no row in `churn_events`.
   - **Day 4 / SQL / Power BI Guardrail:** Never conflate account-level churn (`accounts.churn_flag`), subscription-level churn (`subscriptions.churn_flag`, 486 rows matching `end_date` 1:1), and event-level churn (`churn_events`). Document each denominator explicitly in SQL and DAX.

5. **Intentional Domain Nulls (Preserve as Null):**
   - `subscriptions.end_date` (4,514 nulls = 90.28%): Represents active/non-churned subscriptions (`churn_flag == False`).
   - `support_tickets.satisfaction_score` (825 nulls = 41.25%): Represents unrated tickets; do not impute with mean/median.
   - `churn_events.feedback_text` (148 nulls = 24.67%): Represents churn events without optional customer feedback; standardize nulls to `"No feedback provided"` or retain `NULL` in SQL.