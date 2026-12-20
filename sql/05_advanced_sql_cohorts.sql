-- =============================================================================
-- RavenStack SaaS Revenue & Subscription Analytics
-- Day 11: Advanced SQL — CTEs, Window Functions & Cohort Retention
-- File: sql/05_advanced_sql_cohorts.sql
--
-- Usage:
--   psql -U postgres -d ravenstack_analytics -f sql/05_advanced_sql_cohorts.sql
-- =============================================================================

SET search_path TO ravenstack, public;

-- -----------------------------------------------------------------------------
-- 1. MONTHLY NEW SUBSCRIPTION MRR, CUMULATIVE MRR & MoM GROWTH (LAG + SUM OVER)
-- -----------------------------------------------------------------------------
WITH monthly_mrr AS (
    SELECT
        DATE_TRUNC('month', start_date)::DATE AS start_month,
        COUNT(*) AS new_subs,
        COUNT(*) FILTER (WHERE effective_status = 'active_paid') AS new_active_paid_subs,
        COALESCE(SUM(mrr_amount) FILTER (WHERE effective_status = 'active_paid'), 0) AS new_active_paid_mrr
    FROM subscriptions
    GROUP BY DATE_TRUNC('month', start_date)::DATE
)
SELECT
    TO_CHAR(start_month, 'YYYY-MM') AS month,
    new_subs,
    new_active_paid_subs,
    new_active_paid_mrr,
    SUM(new_active_paid_mrr) OVER (ORDER BY start_month) AS cumulative_active_paid_mrr,
    LAG(new_active_paid_mrr) OVER (ORDER BY start_month) AS prev_month_mrr,
    ROUND(
        100.0 * (new_active_paid_mrr - LAG(new_active_paid_mrr) OVER (ORDER BY start_month))
        / NULLIF(LAG(new_active_paid_mrr) OVER (ORDER BY start_month), 0),
        2
    ) AS mom_growth_pct
FROM monthly_mrr
ORDER BY start_month;

-- -----------------------------------------------------------------------------
-- 2. TOP 3 ACCOUNTS BY ACTIVE PAID MRR WITHIN EACH INDUSTRY (DENSE_RANK)
-- -----------------------------------------------------------------------------
WITH ranked_accounts AS (
    SELECT
        industry,
        account_id,
        account_name,
        country,
        active_paid_mrr,
        active_paid_seats,
        DENSE_RANK() OVER (
            PARTITION BY industry
            ORDER BY active_paid_mrr DESC, account_id ASC
        ) AS mrr_rank_in_industry
    FROM v_account_360
)
SELECT
    industry,
    mrr_rank_in_industry,
    account_id,
    account_name,
    country,
    active_paid_mrr,
    active_paid_seats
FROM ranked_accounts
WHERE mrr_rank_in_industry <= 3
ORDER BY industry, mrr_rank_in_industry;

-- -----------------------------------------------------------------------------
-- 3. SIGNUP COHORT RETENTION & CHURN SUMMARY (By Quarter)
-- -----------------------------------------------------------------------------
WITH cohort_base AS (
    SELECT
        a.signup_quarter,
        a.account_id,
        a.churn_flag,
        v.active_paid_mrr,
        v.total_churn_events,
        v.escalated_tickets
    FROM accounts a
    INNER JOIN v_account_360 v
        ON a.account_id = v.account_id
)
SELECT
    signup_quarter,
    COUNT(*) AS cohort_accounts,
    COUNT(*) FILTER (WHERE NOT churn_flag) AS retained_accounts,
    COUNT(*) FILTER (WHERE churn_flag) AS churned_accounts,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE NOT churn_flag) / NULLIF(COUNT(*), 0),
        2
    ) AS retention_rate_pct,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE churn_flag) / NULLIF(COUNT(*), 0),
        2
    ) AS churn_rate_pct,
    SUM(active_paid_mrr) AS cohort_active_paid_mrr,
    ROUND(AVG(active_paid_mrr), 2) AS avg_mrr_per_account
FROM cohort_base
GROUP BY signup_quarter
ORDER BY signup_quarter;

-- -----------------------------------------------------------------------------
-- 4. MONTHLY CHURN EVENTS & REFUND TREND WITH ROLLING 3-MONTH AVERAGE
-- -----------------------------------------------------------------------------
WITH monthly_churn AS (
    SELECT
        churn_month,
        COUNT(*) AS churn_events,
        COUNT(DISTINCT account_id) AS distinct_accounts,
        SUM(refund_amount_usd) AS total_refunds_usd
    FROM churn_events
    GROUP BY churn_month
)
SELECT
    churn_month,
    churn_events,
    distinct_accounts,
    total_refunds_usd,
    ROUND(
        AVG(churn_events) OVER (
            ORDER BY churn_month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS rolling_3m_avg_churn_events
FROM monthly_churn
ORDER BY churn_month;

-- -----------------------------------------------------------------------------
-- 5. ACCOUNT HEALTH & RISK SEGMENTATION VIEW (For Power BI & Executive Summary)
-- -----------------------------------------------------------------------------
DROP VIEW IF EXISTS v_account_health_segments;

CREATE VIEW v_account_health_segments AS
SELECT
    account_id,
    account_name,
    industry,
    country,
    referral_source,
    account_plan_tier,
    account_churn_flag,
    active_paid_mrr,
    active_paid_arr,
    total_usage_count,
    total_tickets,
    escalated_tickets,
    avg_csat_score,
    total_churn_events,
    CASE
        WHEN account_churn_flag THEN 'Churned'
        WHEN total_churn_events > 0
             OR escalated_tickets >= 2
             OR (avg_csat_score IS NOT NULL AND avg_csat_score < 3.0)
            THEN 'At Risk'
        WHEN active_paid_mrr >= 20000 AND total_usage_count >= 500
            THEN 'Healthy - High Value'
        ELSE 'Healthy - Standard'
    END AS health_segment
FROM v_account_360;

-- Segment distribution & MRR exposure
SELECT
    health_segment,
    COUNT(*) AS account_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_accounts,
    SUM(active_paid_mrr) AS active_paid_mrr,
    ROUND(100.0 * SUM(active_paid_mrr) / NULLIF(SUM(SUM(active_paid_mrr)) OVER (), 0), 2) AS pct_of_mrr
FROM v_account_health_segments
GROUP BY health_segment
ORDER BY active_paid_mrr DESC;