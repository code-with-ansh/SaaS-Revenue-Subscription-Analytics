-- =============================================================================
-- RavenStack SaaS Revenue & Subscription Analytics
-- Day 8: PostgreSQL Database Schema & Constraints
-- File: sql/01_create_schema.sql
-- =============================================================================

-- Optional: Create database (run separately if not already connected to it)
-- CREATE DATABASE ravenstack_analytics;
-- \c ravenstack_analytics;

-- Create dedicated schema
CREATE SCHEMA IF NOT EXISTS ravenstack;
SET search_path TO ravenstack, public;

-- Drop tables in reverse dependency order for idempotent re-runs
DROP TABLE IF EXISTS churn_events CASCADE;
DROP TABLE IF EXISTS support_tickets CASCADE;
DROP TABLE IF EXISTS feature_usage CASCADE;
DROP TABLE IF EXISTS subscriptions CASCADE;
DROP TABLE IF EXISTS accounts CASCADE;

-- =============================================================================
-- 1. ACCOUNTS (Parent Dimension Table — 500 rows)
-- =============================================================================
CREATE TABLE accounts (
    account_id              VARCHAR(20)     PRIMARY KEY,
    account_name            VARCHAR(100)    NOT NULL,
    industry                VARCHAR(50)     NOT NULL,
    country                 CHAR(2)         NOT NULL,
    signup_date             DATE            NOT NULL,
    referral_source         VARCHAR(50)     NOT NULL,
    plan_tier               VARCHAR(20)     NOT NULL CHECK (plan_tier IN ('basic', 'pro', 'enterprise')),
    seats                   INTEGER         NOT NULL CHECK (seats >= 1),
    is_trial                BOOLEAN         NOT NULL DEFAULT FALSE,
    churn_flag              BOOLEAN         NOT NULL DEFAULT FALSE,
    -- Engineered features (Day 5)
    account_tenure_days     INTEGER         NOT NULL CHECK (account_tenure_days >= 0),
    tenure_cohort           VARCHAR(20)     NOT NULL,
    signup_month            CHAR(7)         NOT NULL,
    signup_quarter          CHAR(6)         NOT NULL,
    total_subscriptions     INTEGER         NOT NULL DEFAULT 0,
    active_subscriptions    INTEGER         NOT NULL DEFAULT 0,
    churned_subscriptions   INTEGER         NOT NULL DEFAULT 0,
    active_mrr_total        NUMERIC(12, 2)  NOT NULL DEFAULT 0.00,
    active_arr_total        NUMERIC(14, 2)  NOT NULL DEFAULT 0.00,
    total_usage_records     INTEGER         NOT NULL DEFAULT 0,
    total_usage_count       INTEGER         NOT NULL DEFAULT 0,
    total_error_count       INTEGER         NOT NULL DEFAULT 0,
    total_tickets           INTEGER         NOT NULL DEFAULT 0,
    escalated_tickets       INTEGER         NOT NULL DEFAULT 0,
    avg_resolution_hours    NUMERIC(8, 2),
    avg_satisfaction_score  NUMERIC(4, 2),
    total_churn_records     INTEGER         NOT NULL DEFAULT 0,
    churn_loss_events       INTEGER         NOT NULL DEFAULT 0,
    reactivation_events     INTEGER         NOT NULL DEFAULT 0,
    total_refund_usd        NUMERIC(12, 2)  NOT NULL DEFAULT 0.00
);

-- =============================================================================
-- 2. SUBSCRIPTIONS (Fact/History Table — 5,000 rows)
-- =============================================================================
CREATE TABLE subscriptions (
    subscription_id             VARCHAR(20)     PRIMARY KEY,
    account_id                  VARCHAR(20)     NOT NULL REFERENCES accounts(account_id) ON DELETE RESTRICT,
    start_date                  DATE            NOT NULL,
    end_date                    DATE,
    plan_tier                   VARCHAR(20)     NOT NULL CHECK (plan_tier IN ('basic', 'pro', 'enterprise')),
    seats                       INTEGER         NOT NULL CHECK (seats >= 1),
    mrr_amount                  INTEGER         NOT NULL CHECK (mrr_amount >= 0),
    arr_amount                  INTEGER         NOT NULL CHECK (arr_amount >= 0),
    is_trial                    BOOLEAN         NOT NULL DEFAULT FALSE,
    upgrade_flag                BOOLEAN         NOT NULL DEFAULT FALSE,
    downgrade_flag              BOOLEAN         NOT NULL DEFAULT FALSE,
    churn_flag                  BOOLEAN         NOT NULL DEFAULT FALSE,
    billing_frequency           VARCHAR(20)     NOT NULL CHECK (billing_frequency IN ('monthly', 'annual')),
    auto_renew_flag             BOOLEAN         NOT NULL DEFAULT TRUE,
    -- Engineered features (Day 5)
    effective_status            VARCHAR(20)     NOT NULL CHECK (effective_status IN ('active_paid', 'active_trial', 'churned_paid', 'churned_trial')),
    is_censored_duration        BOOLEAN         NOT NULL,
    subscription_duration_days  INTEGER         NOT NULL CHECK (subscription_duration_days >= 0),
    mrr_per_seat                NUMERIC(10, 2)  NOT NULL CHECK (mrr_per_seat >= 0.00),
    plan_change_type            VARCHAR(30)     NOT NULL CHECK (plan_change_type IN ('none', 'upgrade_only', 'downgrade_only', 'both_upgrade_and_downgrade')),
    start_month                 CHAR(7)         NOT NULL,
    start_quarter               CHAR(6)         NOT NULL,
    -- Temporal & financial consistency checks
    CONSTRAINT chk_sub_dates CHECK (end_date IS NULL OR end_date >= start_date),
    CONSTRAINT chk_sub_arr CHECK (arr_amount = mrr_amount * 12)
);

-- =============================================================================
-- 3. FEATURE_USAGE (Telemetry Fact Table — 25,000 rows)
-- Uses surrogate usage_pk to resolve 21 raw_usage_id hash collisions from Day 3
-- =============================================================================
CREATE TABLE feature_usage (
    usage_pk                    VARCHAR(20)     PRIMARY KEY,
    subscription_id             VARCHAR(20)     NOT NULL REFERENCES subscriptions(subscription_id) ON DELETE RESTRICT,
    usage_date                  DATE            NOT NULL,
    feature_name                VARCHAR(50)     NOT NULL,
    usage_count                 INTEGER         NOT NULL CHECK (usage_count >= 0),
    usage_duration_secs         INTEGER         NOT NULL CHECK (usage_duration_secs >= 0),
    error_count                 INTEGER         NOT NULL CHECK (error_count >= 0),
    is_beta_feature             BOOLEAN         NOT NULL DEFAULT FALSE,
    raw_usage_id                VARCHAR(20)     NOT NULL,
    is_duplicate_raw_usage_id   BOOLEAN         NOT NULL DEFAULT FALSE,
    -- Engineered features (Day 5)
    avg_secs_per_use            NUMERIC(10, 2)  NOT NULL DEFAULT 0.00,
    error_rate                  NUMERIC(6, 4)   NOT NULL DEFAULT 0.0000,
    has_error                   BOOLEAN         NOT NULL DEFAULT FALSE,
    account_id                  VARCHAR(20)     NOT NULL REFERENCES accounts(account_id) ON DELETE RESTRICT,
    is_within_sub_window        BOOLEAN         NOT NULL,
    usage_month                 CHAR(7)         NOT NULL
);

-- =============================================================================
-- 4. SUPPORT_TICKETS (Service Fact Table — 2,000 rows)
-- =============================================================================
CREATE TABLE support_tickets (
    ticket_id                   VARCHAR(20)     PRIMARY KEY,
    account_id                  VARCHAR(20)     NOT NULL REFERENCES accounts(account_id) ON DELETE RESTRICT,
    submitted_at                TIMESTAMP       NOT NULL,
    closed_at                   TIMESTAMP       NOT NULL,
    resolution_time_hours       NUMERIC(8, 2)   NOT NULL CHECK (resolution_time_hours >= 0),
    priority                    VARCHAR(20)     NOT NULL CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    first_response_time_minutes INTEGER         NOT NULL CHECK (first_response_time_minutes >= 0),
    has_satisfaction_score      BOOLEAN         NOT NULL,
    satisfaction_score          NUMERIC(3, 1)   CHECK (satisfaction_score IS NULL OR (satisfaction_score BETWEEN 1.0 AND 5.0)),
    escalation_flag             BOOLEAN         NOT NULL DEFAULT FALSE,
    -- Engineered features (Day 5)
    turnaround_hours_calc       NUMERIC(8, 2)   NOT NULL CHECK (turnaround_hours_calc >= 0),
    resolution_sla_bucket       VARCHAR(20)     NOT NULL,
    first_response_sla_bucket   VARCHAR(20)     NOT NULL,
    is_low_satisfaction         BOOLEAN,
    submitted_month             CHAR(7)         NOT NULL,
    CONSTRAINT chk_ticket_timestamps CHECK (closed_at >= submitted_at)
);

-- =============================================================================
-- 5. CHURN_EVENTS (Lifecycle Event Table — 600 rows)
-- =============================================================================
CREATE TABLE churn_events (
    churn_event_id              VARCHAR(20)     PRIMARY KEY,
    account_id                  VARCHAR(20)     NOT NULL REFERENCES accounts(account_id) ON DELETE RESTRICT,
    churn_date                  DATE            NOT NULL,
    reason_code                 VARCHAR(50)     NOT NULL,
    refund_amount_usd           NUMERIC(10, 2)  NOT NULL DEFAULT 0.00 CHECK (refund_amount_usd >= 0),
    preceding_upgrade_flag      BOOLEAN         NOT NULL DEFAULT FALSE,
    preceding_downgrade_flag    BOOLEAN         NOT NULL DEFAULT FALSE,
    is_reactivation             BOOLEAN         NOT NULL DEFAULT FALSE,
    has_feedback_text           BOOLEAN         NOT NULL,
    feedback_text               VARCHAR(100)    NOT NULL,
    -- Engineered features (Day 5)
    net_churn_type              VARCHAR(20)     NOT NULL CHECK (net_churn_type IN ('churn_loss', 'reactivation')),
    has_refund                  BOOLEAN         NOT NULL,
    preceding_change_type       VARCHAR(30)     NOT NULL CHECK (preceding_change_type IN ('none', 'upgrade_only', 'downgrade_only', 'both_upgrade_and_downgrade')),
    churn_month                 CHAR(7)         NOT NULL,
    churn_quarter               CHAR(6)         NOT NULL
);

-- =============================================================================
-- 6. PERFORMANCE INDEXES (For Analytical Joins & Filtering)
-- =============================================================================
CREATE INDEX idx_sub_account_id     ON subscriptions(account_id);
CREATE INDEX idx_sub_status_tier    ON subscriptions(effective_status, plan_tier);
CREATE INDEX idx_sub_start_month    ON subscriptions(start_month);

CREATE INDEX idx_usg_sub_id         ON feature_usage(subscription_id);
CREATE INDEX idx_usg_account_id     ON feature_usage(account_id);
CREATE INDEX idx_usg_feature_month  ON feature_usage(feature_name, usage_month);

CREATE INDEX idx_tkt_account_id     ON support_tickets(account_id);
CREATE INDEX idx_tkt_priority_esc   ON support_tickets(priority, escalation_flag);
CREATE INDEX idx_tkt_submitted_mth  ON support_tickets(submitted_month);

CREATE INDEX idx_chn_account_id     ON churn_events(account_id);
CREATE INDEX idx_chn_month_type     ON churn_events(churn_month, net_churn_type);