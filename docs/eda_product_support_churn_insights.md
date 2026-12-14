# Day 7 EDA: Product Engagement, Support & Churn Insights

Generated automatically by `src/eda_product_support_churn.py` from engineered feature tables.

## 1. Product Adoption & Beta Feature Telemetry
- **Total Usage Logs:** 25,000 records representing **250,525** total feature executions and **21,126.4** active usage hours.
- **Feature Catalog Breadth:** 40 distinct features (40 Core/GA, 40 Beta).
- **Beta Usage Share:** 2,544 usage records (10.18% of logs) involve Beta features.
- **Error Rate Comparison:** Core features average `0.0641` errors/use vs. Beta features at `0.0633` errors/use.

## 2. Support Volume, SLA Resolution & Customer Satisfaction
- **Total Support Tickets:** 2,000 across 492 unique accounts (98.4% of all accounts).
- **Escalation Rate:** 95 escalated tickets (4.75%).
- **Turnaround Metrics:** Mean resolution time = **35.86 hours** (Median: 35.0h); Mean first response = **88.5 minutes**.
- **Customer Satisfaction (CSAT):** Rated on 1,175 tickets (58.8% response rate) with mean score **3.98 / 5.00**.

### Support Breakdown by Priority
| Priority | Tickets | Escalated | Escalation % | Avg Resolution (h) | Avg 1st Response (m) | Avg CSAT (Rated) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `low` | 485 | 23 | 4.7% | 36.35 | 91.2 | 4.02 |
| `medium` | 491 | 25 | 5.1% | 35.59 | 85.9 | 3.93 |
| `high` | 510 | 24 | 4.7% | 36.96 | 91.4 | 4.00 |
| `urgent` | 514 | 23 | 4.5% | 34.57 | 85.5 | 3.97 |

## 3. Churn Events, Reasons & Reactivations
- **Total Churn Event Records:** 600 across 352 unique accounts.
- **Loss vs. Reactivation Split:** **539** churn loss events (89.8%) vs. **61** reactivation events (10.2%).
- **Current Account-Level Churn:** 110 of 500 accounts (22.0%) currently have `accounts.churn_flag = True`.
- **Refund Exposure:** 142 events issued refunds totaling **$8,652.25** (mean `$60.93` per refunded event).

### Churn Events by Reason Code
| Reason Code | Events | Share % | Reactivations | Refund Total ($) |
| :--- | :---: | :---: | :---: | :---: |
| `budget` | 104 | 17.3% | 12 | $1,247.54 |
| `competitor` | 92 | 15.3% | 12 | $1,203.53 |
| `features` | 114 | 19.0% | 13 | $1,905.90 |
| `pricing` | 91 | 15.2% | 9 | $1,333.25 |
| `support` | 104 | 17.3% | 6 | $1,219.64 |
| `unknown` | 95 | 15.8% | 9 | $1,742.39 |

## 4. Active vs. Churned Account Behavioral Comparison
| Metric (Account Grain) | Active Accounts (n=390) | Churned Accounts (n=110) |
| :--- | :---: | :---: |
| Avg Total Subscriptions | 9.92 | 10.29 |
| Avg Feature Usage Count | 495.1 | 522.0 |
| Avg Error Count | 28.23 | 28.15 |
| Avg Support Tickets | 4.02 | 3.93 |
| Avg Escalated Tickets | 0.18 | 0.22 |
| Avg CSAT Score | 3.95 | 4.00 |

## 5. Data-Backed Questions for PostgreSQL Analysis (Days 10–13)
1. **MRR Retention & Cohort Decay:** What is the 3-, 6-, and 12-month subscription and account retention rate by `signup_quarter` and initial `plan_tier`?
2. **Support Escalation & Churn Correlation:** Do accounts with >=2 escalated tickets or CSAT <= 3.0 exhibit significantly higher churn event frequency and refund rates in SQL window analyses?
3. **Beta Feature Stickiness vs. Friction:** Which specific features (`feature_1`..`feature_40`) correlate with higher active MRR retention, and do high error rates in beta features precede subscription downgrades or churn events?
4. **Reactivation Recovery Economics:** Of the 61 reactivation events, how many accounts currently remain active (`accounts.churn_flag = False`), and what is their current active MRR contribution?
5. **Enterprise Concentration Risk:** Since Enterprise accounts represent 74.3% of Active MRR ($7.55M), which Enterprise accounts show warning signals (recent support escalations, declining usage, or `auto_renew_flag = False`)?

## 6. Visual Outputs Saved
- `reports/figures/day7_feature_beta_usage.png`
- `reports/figures/day7_support_analytics.png`
- `reports/figures/day7_churn_reactivations.png`
- `reports/figures/day7_engagement_churn_comparison.png`