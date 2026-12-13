# Day 6 EDA: Customer, Subscription & Revenue Insights

Generated automatically by `src/eda_revenue.py` from `accounts_features.csv` and `subscriptions_features.csv`.

## 1. Headline Revenue & Subscription Metrics (as of 2024-12-31)
- **Total Accounts:** 500 across 5 industries and 7 countries.
- **Total Historical Subscriptions:** 5,000 (4,514 active, 486 churned).
- **Active Paid Subscriptions:** 3,814 (excludes 700 active `$0` trial subscriptions).
- **Active MRR (Paid Base):** `$10,159,608.00` | **Active ARR:** `$121,915,296.00`.
- **Average MRR per Active Paid Subscription:** `$2,663.77` (Median: `$1,225.00`).
- **Average MRR across All Active Subscriptions (incl. $0 trials):** `$2,250.69`.

## 2. Active Paid Revenue Breakdown by Plan Tier
| Plan Tier | Active Paid Subs | Share of Subs | Total Seats | Avg Seats | Total Active MRR | Share of MRR | Avg MRR | Median MRR | Avg MRR/Seat |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `basic` | 1,228 | 32.2% | 36,206 | 29.5 | $687,914.00 | 6.8% | $560.19 | $456.00 | $19.00 |
| `pro` | 1,282 | 33.6% | 39,282 | 30.6 | $1,924,818.00 | 18.9% | $1,501.42 | $1,225.00 | $49.00 |
| `enterprise` | 1,304 | 34.2% | 37,924 | 29.1 | $7,546,876.00 | 74.3% | $5,787.48 | $4,577.00 | $199.00 |

## 3. Active Paid Revenue Breakdown by Billing Frequency
| Billing Frequency | Active Paid Subs | Share of Subs | Total Active MRR | Share of MRR | Avg MRR |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `annual` | 1,871 | 49.1% | $5,048,025.00 | 49.7% | $2,698.04 |
| `monthly` | 1,943 | 50.9% | $5,111,583.00 | 50.3% | $2,630.77 |

## 4. Plan Change & Guardrail Observations
- **Plan Change Distribution (All 5,000 Subscriptions):** `{'none': 4276, 'upgrade_only': 506, 'downgrade_only': 195, 'both_upgrade_and_downgrade': 23}`.
- **Trial Isolation:** Zero-dollar trial subscriptions (`is_trial=True`) account for 778 total subscriptions and must be filtered or segmented when computing ARPU/average revenue per paid subscription.
- **Visual Outputs Saved:**
  - `reports/figures/day6_account_mix.png`
  - `reports/figures/day6_plan_billing_mix.png`
  - `reports/figures/day6_mrr_seat_distributions.png`
  - `reports/figures/day6_monthly_revenue_trends.png`