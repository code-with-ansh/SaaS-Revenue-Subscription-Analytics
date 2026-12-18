-- =============================================================================
-- RavenStack SaaS Revenue & Subscription Analytics
-- Day 9: Post-Load Validation & Python-to-PostgreSQL Reconciliation
-- File: sql/03_validation_queries.sql
-- =============================================================================

SET search_path TO ravenstack, public;

-- -----------------------------------------------------------------------------
-- 1. ROW COUNT RECONCILIATION (Expected total: 33,100)
-- -----------------------------------------------------------------------------
SELECT 'accounts' AS table_name, COUNT(*) AS actual_rows, 500 AS expected_rows,
       CASE WHEN COUNT(*) = 500 THEN 'MATCH' ELSE 'MISMATCH' END AS status
FROM accounts
UNION ALL
SELECT 'subscriptions', COUNT(*), 5000,
       CASE WHEN COUNT(*) = 5000 THEN 'MATCH' ELSE 'MISMATCH' END
FROM subscriptions
UNION ALL
SELECT 'feature_usage', COUNT(*), 25000,
       CASE WHEN COUNT(*) = 25000 THEN 'MATCH' ELSE 'MISMATCH' END
FROM feature_usage
UNION ALL
SELECT 'support_tickets', COUNT(*), 2000,
       CASE WHEN COUNT(*) = 2000 THEN 'MATCH' ELSE 'MISMATCH' END
FROM support_tickets
UNION ALL
SELECT 'churn_events', COUNT(*), 600,
       CASE WHEN COUNT(*) = 600 THEN 'MATCH' ELSE 'MISMATCH' END
FROM churn_events;

-- -----------------------------------------------------------------------------
-- 2. PRIMARY KEY UNIQUENESS CHECK
-- -----------------------------------------------------------------------------
SELECT 'accounts.account_id' AS pk_check,
       COUNT(*) - COUNT(DISTINCT account_id) AS duplicate_keys
FROM accounts
UNION ALL
SELECT 'subscriptions.subscription_id',
       COUNT(*) - COUNT(DISTINCT subscription_id)
FROM subscriptions
UNION ALL
SELECT 'feature_usage.usage_pk',
       COUNT(*) - COUNT(DISTINCT usage_pk)
FROM feature_usage
UNION ALL
SELECT 'support_tickets.ticket_id',
       COUNT(*) - COUNT(DISTINCT ticket_id)
FROM support_tickets
UNION ALL
SELECT 'churn_events.churn_event_id',
       COUNT(*) - COUNT(DISTINCT churn_event_id)
FROM churn_events;

-- -----------------------------------------------------------------------------
-- 3. NULL CHECK ON EXPECTED DOMAIN NULLS
-- Expected: end_date = 4,514 | satisfaction_score = 825 | is_low_satisfaction = 825
-- -----------------------------------------------------------------------------
SELECT
    (SELECT COUNT(*) FROM subscriptions WHERE end_date IS NULL) AS sub_end_date_nulls,
    (SELECT COUNT(*) FROM support_tickets WHERE satisfaction_score IS NULL) AS tkt_csat_nulls,
    (SELECT COUNT(*) FROM support_tickets WHERE is_low_satisfaction IS NULL) AS tkt_low_csat_flag_nulls,
    (SELECT COUNT(*) FROM churn_events WHERE feedback_text = 'no_feedback_provided') AS chn_default_feedback_rows;

-- -----------------------------------------------------------------------------
-- 4. ORPHAN FOREIGN KEY CHECK (All must return 0)
-- -----------------------------------------------------------------------------
SELECT 'subscriptions -> accounts' AS fk_check, COUNT(*) AS orphan_rows
FROM subscriptions s LEFT JOIN accounts a ON s.account_id = a.account_id
WHERE a.account_id IS NULL
UNION ALL
SELECT 'feature_usage -> subscriptions', COUNT(*)
FROM feature_usage u LEFT JOIN subscriptions s ON u.subscription_id = s.subscription_id
WHERE s.subscription_id IS NULL
UNION ALL
SELECT 'support_tickets -> accounts', COUNT(*)
FROM support_tickets t LEFT JOIN accounts a ON t.account_id = a.account_id
WHERE a.account_id IS NULL
UNION ALL
SELECT 'churn_events -> accounts', COUNT(*)
FROM churn_events c LEFT JOIN accounts a ON c.account_id = a.account_id
WHERE a.account_id IS NULL;

-- -----------------------------------------------------------------------------
-- 5. DAY 6 PYTHON BENCHMARK RECONCILIATION
-- Expected:
--   total_active_subs       = 4,514
--   active_paid_subs        = 3,814
--   active_paid_mrr         = 10,159,608
--   active_paid_arr         = 121,915,296
-- -----------------------------------------------------------------------------
SELECT
    COUNT(*) FILTER (WHERE NOT churn_flag) AS total_active_subs,
    COUNT(*) FILTER (WHERE effective_status = 'active_paid') AS active_paid_subs,
    COUNT(*) FILTER (WHERE effective_status = 'active_trial') AS active_trial_subs,
    COUNT(*) FILTER (WHERE churn_flag) AS churned_subs,
    SUM(mrr_amount) FILTER (WHERE effective_status = 'active_paid') AS active_paid_mrr,
    SUM(arr_amount) FILTER (WHERE effective_status = 'active_paid') AS active_paid_arr
FROM subscriptions;