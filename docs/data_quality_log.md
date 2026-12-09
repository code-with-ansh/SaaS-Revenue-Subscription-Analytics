# RavenStack Dataset Profiling & Initial Data Quality Log

Generated automatically by `src/profile_data.py` on **Day 2** of the execution schedule.

## Executive Row Count Check
| Table | CSV File | Actual Rows | Expected Rows | Status |
| :--- | :--- | :---: | :---: | :---: |
| `accounts` | `ravenstack_accounts.csv` | 500 | 500 | MATCH |
| `subscriptions` | `ravenstack_subscriptions.csv` | 5,000 | 5,000 | MATCH |
| `feature_usage` | `ravenstack_feature_usage.csv` | 25,000 | 25,000 | MATCH |
| `support_tickets` | `ravenstack_support_tickets.csv` | 2,000 | 2,000 | MATCH |
| `churn_events` | `ravenstack_churn_events.csv` | 600 | 600 | MATCH |
| **Total** | **All 5 tables** | **33,100** | **33,100** | **MATCH** |

---

## Table: `accounts`
- **Shape:** 500 rows x 10 columns
- **Exact Duplicate Rows:** 0

### 1. Column Overview (Types, Nulls & Cardinality)
| Column | Dtype | Non-Null | Null Count | Null % | Unique Values | Sample Values |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `account_id` | `str` | 500 | 0 | 0.00% | 500 | `A-2e4581, A-43a9e3, A-0a282f` |
| `account_name` | `str` | 500 | 0 | 0.00% | 500 | `Company_0, Company_1, Company_2` |
| `industry` | `str` | 500 | 0 | 0.00% | 5 | `EdTech, FinTech, DevTools` |
| `country` | `str` | 500 | 0 | 0.00% | 7 | `US, IN, UK` |
| `signup_date` | `str` | 500 | 0 | 0.00% | 370 | `2024-10-16, 2023-08-17, 2024-08-27` |
| `referral_source` | `str` | 500 | 0 | 0.00% | 5 | `partner, other, organic` |
| `plan_tier` | `str` | 500 | 0 | 0.00% | 3 | `Basic, Enterprise, Pro` |
| `seats` | `int64` | 500 | 0 | 0.00% | 73 | `9, 18, 1` |
| `is_trial` | `bool` | 500 | 0 | 0.00% | 2 | `False, True` |
| `churn_flag` | `bool` | 500 | 0 | 0.00% | 2 | `False, True` |

### 2. Numeric Ranges & Descriptive Statistics
| Column | Count | Mean | Std | Min | 25% | 50% (Median) | 75% | Max |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `seats` | 500 | 20.56 | 21.04 | 1.00 | 5.00 | 15.00 | 28.00 | 163.00 |

### 3. Categorical & Date Column Summary
| Column | Unique Count | Top Value | Top Freq | Min (Lexical/Date) | Max (Lexical/Date) |
| :--- | :---: | :--- | :---: | :--- | :--- |
| `account_id` | 500 | `A-00bed1` | 1 | `A-00bed1` | `A-ffdfd5` |
| `account_name` | 500 | `Company_0` | 1 | `Company_0` | `Company_99` |
| `industry` | 5 | `DevTools` | 113 | `Cybersecurity` | `HealthTech` |
| `country` | 7 | `US` | 291 | `AU` | `US` |
| `signup_date` | 370 | `2024-10-22` | 4 | `2023-01-02` | `2024-12-31` |
| `referral_source` | 5 | `organic` | 114 | `ads` | `partner` |
| `plan_tier` | 3 | `Pro` | 178 | `Basic` | `Pro` |
| `is_trial` | 2 | `False` | 403 | `False` | `True` |
| `churn_flag` | 2 | `False` | 390 | `False` | `True` |

---

## Table: `subscriptions`
- **Shape:** 5,000 rows x 14 columns
- **Exact Duplicate Rows:** 0

### 1. Column Overview (Types, Nulls & Cardinality)
| Column | Dtype | Non-Null | Null Count | Null % | Unique Values | Sample Values |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `subscription_id` | `str` | 5,000 | 0 | 0.00% | 5,000 | `S-8cec59, S-0f6f44, S-51c0d1` |
| `account_id` | `str` | 5,000 | 0 | 0.00% | 500 | `A-3c1a3f, A-9b9fe9, A-659280` |
| `start_date` | `str` | 5,000 | 0 | 0.00% | 625 | `2023-12-23, 2024-06-11, 2024-11-25` |
| `end_date` | `str` | 486 | 4,514 | 90.28% | 208 | `2024-04-12, 2024-12-13, 2024-08-03` |
| `plan_tier` | `str` | 5,000 | 0 | 0.00% | 3 | `Enterprise, Pro, Basic` |
| `seats` | `int64` | 5,000 | 0 | 0.00% | 123 | `14, 17, 62` |
| `mrr_amount` | `int64` | 5,000 | 0 | 0.00% | 306 | `2786, 833, 0` |
| `arr_amount` | `int64` | 5,000 | 0 | 0.00% | 306 | `33432, 9996, 0` |
| `is_trial` | `bool` | 5,000 | 0 | 0.00% | 2 | `False, True` |
| `upgrade_flag` | `bool` | 5,000 | 0 | 0.00% | 2 | `False, True` |
| `downgrade_flag` | `bool` | 5,000 | 0 | 0.00% | 2 | `False, True` |
| `churn_flag` | `bool` | 5,000 | 0 | 0.00% | 2 | `True, False` |
| `billing_frequency` | `str` | 5,000 | 0 | 0.00% | 2 | `monthly, annual` |
| `auto_renew_flag` | `bool` | 5,000 | 0 | 0.00% | 2 | `True, False` |

### 2. Numeric Ranges & Descriptive Statistics
| Column | Count | Mean | Std | Min | 25% | 50% (Median) | 75% | Max |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `seats` | 5,000 | 29.85 | 23.09 | 1.00 | 14.00 | 24.00 | 40.00 | 189.00 |
| `mrr_amount` | 5,000 | 2,267.75 | 3,421.38 | 0.00 | 285.00 | 931.00 | 2,786.00 | 33,830.00 |
| `arr_amount` | 5,000 | 27,212.99 | 41,056.50 | 0.00 | 3,420.00 | 11,172.00 | 33,432.00 | 405,960.00 |

### 3. Categorical & Date Column Summary
| Column | Unique Count | Top Value | Top Freq | Min (Lexical/Date) | Max (Lexical/Date) |
| :--- | :---: | :--- | :---: | :--- | :--- |
| `subscription_id` | 5,000 | `S-001561` | 1 | `S-001561` | `S-fffeb8` |
| `account_id` | 500 | `A-592832` | 19 | `A-00bed1` | `A-ffdfd5` |
| `start_date` | 625 | `2024-12-10` | 45 | `2023-01-09` | `2024-12-31` |
| `end_date` | 208 | `2024-12-31` | 24 | `2023-04-05` | `2024-12-31` |
| `plan_tier` | 3 | `Enterprise` | 1,723 | `Basic` | `Pro` |
| `is_trial` | 2 | `False` | 4,222 | `False` | `True` |
| `upgrade_flag` | 2 | `False` | 4,471 | `False` | `True` |
| `downgrade_flag` | 2 | `False` | 4,782 | `False` | `True` |
| `churn_flag` | 2 | `False` | 4,514 | `False` | `True` |
| `billing_frequency` | 2 | `monthly` | 2,539 | `annual` | `monthly` |
| `auto_renew_flag` | 2 | `True` | 4,005 | `False` | `True` |

---

## Table: `feature_usage`
- **Shape:** 25,000 rows x 8 columns
- **Exact Duplicate Rows:** 0

### 1. Column Overview (Types, Nulls & Cardinality)
| Column | Dtype | Non-Null | Null Count | Null % | Unique Values | Sample Values |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `usage_id` | `str` | 25,000 | 0 | 0.00% | 24,979 | `U-1c6c24, U-f07cb8, U-096807` |
| `subscription_id` | `str` | 25,000 | 0 | 0.00% | 4,967 | `S-0fcf7d, S-c25263, S-f29e7f` |
| `usage_date` | `str` | 25,000 | 0 | 0.00% | 731 | `2023-07-27, 2023-08-07, 2023-12-07` |
| `feature_name` | `str` | 25,000 | 0 | 0.00% | 40 | `feature_20, feature_5, feature_3` |
| `usage_count` | `int64` | 25,000 | 0 | 0.00% | 27 | `9, 5, 12` |
| `usage_duration_secs` | `int64` | 25,000 | 0 | 0.00% | 4,168 | `5004, 369, 1458` |
| `error_count` | `int64` | 25,000 | 0 | 0.00% | 9 | `0, 2, 1` |
| `is_beta_feature` | `bool` | 25,000 | 0 | 0.00% | 2 | `False, True` |

### 2. Numeric Ranges & Descriptive Statistics
| Column | Count | Mean | Std | Min | 25% | 50% (Median) | 75% | Max |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `usage_count` | 25,000 | 10.02 | 3.14 | 0.00 | 8.00 | 10.00 | 12.00 | 26.00 |
| `usage_duration_secs` | 25,000 | 3,042.20 | 2,056.54 | 0.00 | 1,350.00 | 2,760.00 | 4,400.00 | 12,696.00 |
| `error_count` | 25,000 | 0.56 | 1.01 | 0.00 | 0.00 | 0.00 | 1.00 | 8.00 |

### 3. Categorical & Date Column Summary
| Column | Unique Count | Top Value | Top Freq | Min (Lexical/Date) | Max (Lexical/Date) |
| :--- | :---: | :--- | :---: | :--- | :--- |
| `usage_id` | 24,979 | `U-0c9318` | 2 | `U-0000eb` | `U-ffff15` |
| `subscription_id` | 4,967 | `S-0896f4` | 16 | `S-001561` | `S-fffeb8` |
| `usage_date` | 731 | `2024-10-11` | 53 | `2023-01-01` | `2024-12-31` |
| `feature_name` | 40 | `feature_12` | 659 | `feature_1` | `feature_9` |
| `is_beta_feature` | 2 | `False` | 22,456 | `False` | `True` |

---

## Table: `support_tickets`
- **Shape:** 2,000 rows x 9 columns
- **Exact Duplicate Rows:** 0

### 1. Column Overview (Types, Nulls & Cardinality)
| Column | Dtype | Non-Null | Null Count | Null % | Unique Values | Sample Values |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `ticket_id` | `str` | 2,000 | 0 | 0.00% | 2,000 | `T-0024de, T-4d04b9, T-d5e12f` |
| `account_id` | `str` | 2,000 | 0 | 0.00% | 492 | `A-712f1c, A-e43bf7, A-0f3e88` |
| `submitted_at` | `str` | 2,000 | 0 | 0.00% | 671 | `2023-07-27, 2024-07-08, 2024-10-17` |
| `closed_at` | `str` | 2,000 | 0 | 0.00% | 1,893 | `2023-07-28 03:00:00, 2024-07-09 03:00:00, 2024-10-17 19:00:00` |
| `resolution_time_hours` | `float64` | 2,000 | 0 | 0.00% | 72 | `27.0, 19.0, 47.0` |
| `priority` | `str` | 2,000 | 0 | 0.00% | 4 | `high, urgent, medium` |
| `first_response_time_minutes` | `int64` | 2,000 | 0 | 0.00% | 180 | `74, 144, 93` |
| `satisfaction_score` | `float64` | 1,175 | 825 | 41.25% | 3 | `4.0, 5.0, 3.0` |
| `escalation_flag` | `bool` | 2,000 | 0 | 0.00% | 2 | `False, True` |

### 2. Numeric Ranges & Descriptive Statistics
| Column | Count | Mean | Std | Min | 25% | 50% (Median) | 75% | Max |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `resolution_time_hours` | 2,000 | 35.86 | 21.14 | 1.00 | 17.00 | 35.00 | 54.00 | 72.00 |
| `first_response_time_minutes` | 2,000 | 88.48 | 51.53 | 1.00 | 43.00 | 88.00 | 131.00 | 180.00 |
| `satisfaction_score` | 1,175 | 3.98 | 0.81 | 3.00 | 3.00 | 4.00 | 5.00 | 5.00 |

### 3. Categorical & Date Column Summary
| Column | Unique Count | Top Value | Top Freq | Min (Lexical/Date) | Max (Lexical/Date) |
| :--- | :---: | :--- | :---: | :--- | :--- |
| `ticket_id` | 2,000 | `T-000c31` | 1 | `T-000c31` | `T-ffeda5` |
| `account_id` | 492 | `A-bb3bd4` | 11 | `A-00bed1` | `A-ffc04f` |
| `submitted_at` | 671 | `2024-12-01` | 10 | `2023-01-02` | `2024-12-31` |
| `closed_at` | 1,893 | `2024-03-01 17:00:00` | 3 | `2023-01-03 03:00:00` | `2024-12-31 19:00:00` |
| `priority` | 4 | `urgent` | 514 | `high` | `urgent` |
| `escalation_flag` | 2 | `False` | 1,905 | `False` | `True` |

---

## Table: `churn_events`
- **Shape:** 600 rows x 9 columns
- **Exact Duplicate Rows:** 0

### 1. Column Overview (Types, Nulls & Cardinality)
| Column | Dtype | Non-Null | Null Count | Null % | Unique Values | Sample Values |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `churn_event_id` | `str` | 600 | 0 | 0.00% | 600 | `C-816288, C-5a81e7, C-a174be` |
| `account_id` | `str` | 600 | 0 | 0.00% | 352 | `A-c37cab, A-37f969, A-b07346` |
| `churn_date` | `str` | 600 | 0 | 0.00% | 311 | `2024-10-27, 2024-06-25, 2024-11-12` |
| `reason_code` | `str` | 600 | 0 | 0.00% | 6 | `pricing, support, budget` |
| `refund_amount_usd` | `float64` | 600 | 0 | 0.00% | 142 | `4.03, 96.45, 0.0` |
| `preceding_upgrade_flag` | `bool` | 600 | 0 | 0.00% | 2 | `False, True` |
| `preceding_downgrade_flag` | `bool` | 600 | 0 | 0.00% | 2 | `False, True` |
| `is_reactivation` | `bool` | 600 | 0 | 0.00% | 2 | `False, True` |
| `feedback_text` | `str` | 452 | 148 | 24.67% | 3 | `switched to competitor, missing features, too expensive` |

### 2. Numeric Ranges & Descriptive Statistics
| Column | Count | Mean | Std | Min | 25% | 50% (Median) | 75% | Max |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `refund_amount_usd` | 600 | 14.42 | 39.22 | 0.00 | 0.00 | 0.00 | 0.00 | 392.92 |

### 3. Categorical & Date Column Summary
| Column | Unique Count | Top Value | Top Freq | Min (Lexical/Date) | Max (Lexical/Date) |
| :--- | :---: | :--- | :---: | :--- | :--- |
| `churn_event_id` | 600 | `C-020446` | 1 | `C-020446` | `C-ffc2b8` |
| `account_id` | 352 | `A-0a62f5` | 5 | `A-00bed1` | `A-ffdfd5` |
| `churn_date` | 311 | `2024-12-19` | 7 | `2023-01-25` | `2024-12-31` |
| `reason_code` | 6 | `features` | 114 | `budget` | `unknown` |
| `preceding_upgrade_flag` | 2 | `False` | 477 | `False` | `True` |
| `preceding_downgrade_flag` | 2 | `False` | 547 | `False` | `True` |
| `is_reactivation` | 2 | `False` | 539 | `False` | `True` |
| `feedback_text` | 3 | `too expensive` | 161 | `missing features` | `too expensive` |

---
