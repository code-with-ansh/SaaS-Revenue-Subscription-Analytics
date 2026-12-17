# RavenStack PostgreSQL Entity-Relationship Diagram (ERD)

Schema: `ravenstack` (defined in `sql/01_create_schema.sql` on **Day 8**).

```mermaid
erDiagram
    ACCOUNTS ||--o{ SUBSCRIPTIONS : "has"
    SUBSCRIPTIONS ||--o{ FEATURE_USAGE : "generates"
    ACCOUNTS ||--o{ FEATURE_USAGE : "denormalized_owner"
    ACCOUNTS ||--o{ SUPPORT_TICKETS : "submits"
    ACCOUNTS ||--o{ CHURN_EVENTS : "experiences"

    ACCOUNTS {
        varchar account_id PK
        varchar account_name
        varchar industry
        char country
        date signup_date
        varchar referral_source
        varchar plan_tier
        int seats
        bool is_trial
        bool churn_flag
        int account_tenure_days
        varchar tenure_cohort
        numeric active_mrr_total
        numeric active_arr_total
    }

    SUBSCRIPTIONS {
        varchar subscription_id PK
        varchar account_id FK
        date start_date
        date end_date
        varchar plan_tier
        int seats
        int mrr_amount
        int arr_amount
        bool is_trial
        bool churn_flag
        varchar billing_frequency
        varchar effective_status
        int subscription_duration_days
        varchar plan_change_type
    }

    FEATURE_USAGE {
        varchar usage_pk PK
        varchar subscription_id FK
        varchar account_id FK
        date usage_date
        varchar feature_name
        int usage_count
        int usage_duration_secs
        int error_count
        bool is_beta_feature
        varchar raw_usage_id
        bool is_duplicate_raw_usage_id
        bool is_within_sub_window
    }

    SUPPORT_TICKETS {
        varchar ticket_id PK
        varchar account_id FK
        timestamp submitted_at
        timestamp closed_at
        numeric resolution_time_hours
        varchar priority
        int first_response_time_minutes
        numeric satisfaction_score
        bool escalation_flag
        varchar resolution_sla_bucket
    }

    CHURN_EVENTS {
        varchar churn_event_id PK
        varchar account_id FK
        date churn_date
        varchar reason_code
        numeric refund_amount_usd
        bool is_reactivation
        varchar net_churn_type
        varchar feedback_text
        varchar preceding_change_type
    }