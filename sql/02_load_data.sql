-- =============================================================================
-- RavenStack SaaS Revenue & Subscription Analytics
-- Day 9: Load Engineered CSVs into PostgreSQL
-- File: sql/02_load_data.sql
--
-- Usage (run from the repository root in psql / PowerShell):
--   psql -U postgres -d ravenstack_analytics -f sql/02_load_data.sql
-- =============================================================================

SET search_path TO ravenstack, public;

-- Clear existing data in reverse dependency order for idempotent re-runs
TRUNCATE TABLE
    churn_events,
    support_tickets,
    feature_usage,
    subscriptions,
    accounts
CASCADE;

-- 1. Load ACCOUNTS (500 rows)
\copy accounts FROM 'data/processed/accounts_features.csv' WITH (FORMAT csv, HEADER true, NULL '');

-- 2. Load SUBSCRIPTIONS (5,000 rows)
\copy subscriptions FROM 'data/processed/subscriptions_features.csv' WITH (FORMAT csv, HEADER true, NULL '');

-- 3. Load FEATURE_USAGE (25,000 rows)
\copy feature_usage FROM 'data/processed/feature_usage_features.csv' WITH (FORMAT csv, HEADER true, NULL '');

-- 4. Load SUPPORT_TICKETS (2,000 rows) via temp staging table to convert '0.0'/'1.0' to BOOLEAN
CREATE TEMP TABLE tmp_support_tickets (
    ticket_id                   VARCHAR(20),
    account_id                  VARCHAR(20),
    submitted_at                TIMESTAMP,
    closed_at                   TIMESTAMP,
    resolution_time_hours       NUMERIC(8, 2),
    priority                    VARCHAR(20),
    first_response_time_minutes INTEGER,
    satisfaction_score          NUMERIC(3, 1),
    escalation_flag             BOOLEAN,
    has_satisfaction_score      BOOLEAN,
    turnaround_hours_calc       NUMERIC(8, 2),
    resolution_sla_bucket       VARCHAR(20),
    first_response_sla_bucket   VARCHAR(20),
    is_low_satisfaction_raw     TEXT,
    submitted_month             CHAR(7)
);

\copy tmp_support_tickets FROM 'data/processed/support_tickets_features.csv' WITH (FORMAT csv, HEADER true, NULL '');

INSERT INTO support_tickets (
    ticket_id, account_id, submitted_at, closed_at, resolution_time_hours,
    priority, first_response_time_minutes, satisfaction_score, escalation_flag,
    has_satisfaction_score, turnaround_hours_calc, resolution_sla_bucket,
    first_response_sla_bucket, is_low_satisfaction, submitted_month
)
SELECT
    ticket_id, account_id, submitted_at, closed_at, resolution_time_hours,
    priority, first_response_time_minutes, satisfaction_score, escalation_flag,
    has_satisfaction_score, turnaround_hours_calc, resolution_sla_bucket,
    first_response_sla_bucket,
    CASE
        WHEN is_low_satisfaction_raw IN ('1.0', '1', 'true', 'True', 't') THEN TRUE
        WHEN is_low_satisfaction_raw IN ('0.0', '0', 'false', 'False', 'f') THEN FALSE
        ELSE NULL
    END,
    submitted_month
FROM tmp_support_tickets;

DROP TABLE tmp_support_tickets;

-- 5. Load CHURN_EVENTS (600 rows)
\copy churn_events (churn_event_id, account_id, churn_date, reason_code, refund_amount_usd, preceding_upgrade_flag, preceding_downgrade_flag, is_reactivation, feedback_text, has_feedback_text, net_churn_type, has_refund, preceding_change_type, churn_month, churn_quarter) FROM 'data/processed/churn_events_features.csv' WITH (FORMAT csv, HEADER true, NULL '');

-- Refresh planner statistics after bulk load
ANALYZE accounts;
ANALYZE subscriptions;
ANALYZE feature_usage;
ANALYZE support_tickets;
ANALYZE churn_events;