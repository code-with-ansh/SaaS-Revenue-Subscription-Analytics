-- =============================================================================
-- RavenStack SaaS Revenue & Subscription Analytics
-- Day 10: SQL Foundations, Multi-Table Joins & Core Views
-- File: sql/04_sql_foundations_joins.sql
--
-- Usage:
--   psql -U postgres -d ravenstack_analytics -f sql/04_sql_foundations_joins.sql
-- =============================================================================

SET search_path TO ravenstack, public;

-- -----------------------------------------------------------------------------
-- 1. CORE REVENUE & SUBSCRIPTION SUMMARY BY PLAN TIER
-- -----------------------------------------------------------------------------
SELECT
    s.plan_tier,
    COUNT(*) AS total_subscriptions,
    COUNT(*) FILTER (WHERE s.effective_status = 'active_paid') AS active_paid_subs,
    COUNT(*) FILTER (WHERE s.effective_status = 'active_trial') AS active_trial_subs,
    COUNT(*) FILTER (WHERE s.churn_flag) AS churned_subs,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE s.churn_flag) / NULLIF(COUNT(*), 0),
        2
    ) AS sub_churn_rate_pct,
    SUM(s.mrr_amount) FILTER (WHERE s.effective_status = 'active_paid') AS active_paid_mrr,
    SUM(s.arr_amount) FILTER (WHERE s.effective_status = 'active_paid') AS active_paid_arr,
    ROUND(
        AVG(s.mrr_amount) FILTER (WHERE s.effective_status = 'active_paid'),
        2
    ) AS avg_mrr_per_paid_sub,
    ROUND(
        AVG(s.seats) FILTER (WHERE s.effective_status = 'active_paid'),
        1
    ) AS avg_seats_per_paid_sub
FROM subscriptions s
GROUP BY s.plan_tier
ORDER BY active_paid_mrr DESC;

-- -----------------------------------------------------------------------------
-- 2. ACCOUNTS x SUBSCRIPTIONS: ACTIVE PAID MRR BY INDUSTRY
-- -----------------------------------------------------------------------------
SELECT
    a.industry,
    COUNT(DISTINCT a.account_id) AS total_accounts,
    COUNT(DISTINCT a.account_id) FILTER (
        WHERE s.effective_status = 'active_paid'
    ) AS active_paid_accounts,
    SUM(s.mrr_amount) FILTER (WHERE s.effective_status = 'active_paid') AS active_paid_mrr,
    SUM(s.arr_amount) FILTER (WHERE s.effective_status = 'active_paid') AS active_paid_arr
FROM accounts a
LEFT JOIN subscriptions s
    ON a.account_id = s.account_id
GROUP BY a.industry
ORDER BY active_paid_mrr DESC NULLS LAST;

-- -----------------------------------------------------------------------------
-- 3. ACCOUNTS x SUBSCRIPTIONS: ACTIVE PAID MRR BY COUNTRY & REFERRAL SOURCE
-- -----------------------------------------------------------------------------
SELECT
    a.country,
    a.referral_source,
    COUNT(DISTINCT a.account_id) AS accounts,
    SUM(s.mrr_amount) FILTER (WHERE s.effective_status = 'active_paid') AS active_paid_mrr
FROM accounts a
LEFT JOIN subscriptions s
    ON a.account_id = s.account_id
GROUP BY a.country, a.referral_source
ORDER BY active_paid_mrr DESC NULLS LAST
LIMIT 15;

-- -----------------------------------------------------------------------------
-- 4. SUBSCRIPTIONS x FEATURE_USAGE: ENGAGEMENT & ERROR RATES BY PLAN TIER
-- -----------------------------------------------------------------------------
SELECT
    s.plan_tier,
    COUNT(u.usage_pk) AS usage_events,
    SUM(u.usage_count) AS total_usage_count,
    ROUND(AVG(u.usage_duration_secs), 2) AS avg_duration_secs,
    SUM(u.error_count) AS total_errors,
    ROUND(
        100.0 * SUM(u.error_count) / NULLIF(SUM(u.usage_count), 0),
        2
    ) AS error_rate_pct
FROM subscriptions s
INNER JOIN feature_usage u
    ON s.subscription_id = u.subscription_id
GROUP BY s.plan_tier
ORDER BY total_usage_count DESC;

-- -----------------------------------------------------------------------------
-- 5. ACCOUNTS x SUPPORT_TICKETS: SLA & CSAT BY PRIORITY
-- -----------------------------------------------------------------------------
SELECT
    t.priority,
    COUNT(*) AS ticket_count,
    COUNT(*) FILTER (WHERE t.escalation_flag) AS escalated_tickets,
    ROUND(AVG(t.first_response_time_minutes), 1) AS avg_first_response_mins,
    ROUND(AVG(t.resolution_time_hours), 2) AS avg_resolution_hours,
    ROUND(AVG(t.satisfaction_score), 2) AS avg_csat_score,
    COUNT(*) FILTER (WHERE t.is_low_satisfaction) AS low_csat_tickets
FROM support_tickets t
INNER JOIN accounts a
    ON t.account_id = a.account_id
GROUP BY t.priority
ORDER BY ticket_count DESC;

-- -----------------------------------------------------------------------------
-- 6. ACCOUNTS x CHURN_EVENTS: CHURN REASONS & REFUND EXPOSURE
-- -----------------------------------------------------------------------------
SELECT
    c.reason_code,
    COUNT(*) AS churn_events,
    COUNT(DISTINCT c.account_id) AS distinct_accounts,
    COUNT(*) FILTER (WHERE c.is_reactivation) AS reactivation_events,
    SUM(c.refund_amount_usd) AS total_refunds_usd,
    ROUND(AVG(c.refund_amount_usd), 2) AS avg_refund_usd
FROM churn_events c
INNER JOIN accounts a
    ON c.account_id = a.account_id
GROUP BY c.reason_code
ORDER BY churn_events DESC;

-- -----------------------------------------------------------------------------
-- 7. REUSABLE VIEW: v_account_360
--    Combines all 5 tables safely at account grain using pre-aggregated CTEs
--    to prevent fan-out / double-counting across 1-to-many relationships.
-- -----------------------------------------------------------------------------
DROP VIEW IF EXISTS v_account_360;

CREATE VIEW v_account_360 AS
WITH sub_agg AS (
    SELECT
        account_id,
        COUNT(*) AS total_subscriptions,
        COUNT(*) FILTER (WHERE effective_status = 'active_paid') AS active_paid_subs,
        COUNT(*) FILTER (WHERE churn_flag) AS churned_subs,
        COALESCE(SUM(mrr_amount) FILTER (WHERE effective_status = 'active_paid'), 0) AS active_paid_mrr,
        COALESCE(SUM(arr_amount) FILTER (WHERE effective_status = 'active_paid'), 0) AS active_paid_arr,
        COALESCE(SUM(seats) FILTER (WHERE effective_status = 'active_paid'), 0) AS active_paid_seats
    FROM subscriptions
    GROUP BY account_id
),
usage_agg AS (
    SELECT
        s.account_id,
        COUNT(u.usage_pk) AS usage_events,
        COALESCE(SUM(u.usage_count), 0) AS total_usage_count,
        COALESCE(SUM(u.error_count), 0) AS total_error_count
    FROM subscriptions s
    LEFT JOIN feature_usage u
        ON s.subscription_id = u.subscription_id
    GROUP BY s.account_id
),
ticket_agg AS (
    SELECT
        account_id,
        COUNT(*) AS total_tickets,
        COUNT(*) FILTER (WHERE escalation_flag) AS escalated_tickets,
        ROUND(AVG(satisfaction_score), 2) AS avg_csat_score,
        ROUND(AVG(resolution_time_hours), 2) AS avg_resolution_hours
    FROM support_tickets
    GROUP BY account_id
),
churn_agg AS (
    SELECT
        account_id,
        COUNT(*) AS total_churn_events,
        COUNT(*) FILTER (WHERE is_reactivation) AS reactivation_events,
        COALESCE(SUM(refund_amount_usd), 0) AS total_refunds_usd
    FROM churn_events
    GROUP BY account_id
)
SELECT
    a.account_id,
    a.account_name,
    a.industry,
    a.country,
    a.referral_source,
    a.plan_tier AS account_plan_tier,
    a.churn_flag AS account_churn_flag,
    COALESCE(sa.total_subscriptions, 0) AS total_subscriptions,
    COALESCE(sa.active_paid_subs, 0) AS active_paid_subs,
    COALESCE(sa.churned_subs, 0) AS churned_subs,
    COALESCE(sa.active_paid_mrr, 0) AS active_paid_mrr,
    COALESCE(sa.active_paid_arr, 0) AS active_paid_arr,
    COALESCE(sa.active_paid_seats, 0) AS active_paid_seats,
    COALESCE(ua.usage_events, 0) AS usage_events,
    COALESCE(ua.total_usage_count, 0) AS total_usage_count,
    COALESCE(ua.total_error_count, 0) AS total_error_count,
    COALESCE(ta.total_tickets, 0) AS total_tickets,
    COALESCE(ta.escalated_tickets, 0) AS escalated_tickets,
    ta.avg_csat_score,
    ta.avg_resolution_hours,
    COALESCE(ca.total_churn_events, 0) AS total_churn_events,
    COALESCE(ca.reactivation_events, 0) AS reactivation_events,
    COALESCE(ca.total_refunds_usd, 0) AS total_refunds_usd
FROM accounts a
LEFT JOIN sub_agg sa ON a.account_id = sa.account_id
LEFT JOIN usage_agg ua ON a.account_id = ua.account_id
LEFT JOIN ticket_agg ta ON a.account_id = ta.account_id
LEFT JOIN churn_agg ca ON a.account_id = ca.account_id;

-- Verify v_account_360 grain (must be 500 rows, MRR = 10,159,608, ARR = 121,915,296)
SELECT
    COUNT(*) AS total_accounts,
    SUM(active_paid_mrr) AS total_active_paid_mrr,
    SUM(active_paid_arr) AS total_active_paid_arr,
    SUM(total_tickets) AS total_tickets_sum,
    SUM(total_churn_events) AS total_churn_events_sum
FROM v_account_360;