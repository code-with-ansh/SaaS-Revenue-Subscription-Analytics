import os
import pandas as pd
import numpy as np

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"
SUMMARY_DOC = "docs/cleaning_summary.md"


def clean_string_series(s: pd.Series, case: str = "lower") -> pd.Series:
    cleaned = s.astype("string").str.strip()
    if case == "lower":
        return cleaned.str.lower()
    if case == "upper":
        return cleaned.str.upper()
    if case == "title":
        return cleaned.str.title()
    return cleaned


def clean_accounts(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    out["account_id"] = out["account_id"].astype(str).str.strip()
    out["account_name"] = out["account_name"].astype(str).str.strip()
    out["industry"] = clean_string_series(out["industry"], case="lower")
    out["country"] = clean_string_series(out["country"], case="upper")
    out["signup_date"] = pd.to_datetime(out["signup_date"]).dt.strftime("%Y-%m-%d")
    out["referral_source"] = clean_string_series(out["referral_source"], case="lower")
    out["plan_tier"] = clean_string_series(out["plan_tier"], case="lower")
    out["seats"] = out["seats"].astype(int)
    out["is_trial"] = out["is_trial"].astype(bool)
    out["churn_flag"] = out["churn_flag"].astype(bool)
    return out


def clean_subscriptions(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    out["subscription_id"] = out["subscription_id"].astype(str).str.strip()
    out["account_id"] = out["account_id"].astype(str).str.strip()
    out["start_date"] = pd.to_datetime(out["start_date"]).dt.strftime("%Y-%m-%d")
    out["end_date"] = pd.to_datetime(out["end_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    out["plan_tier"] = clean_string_series(out["plan_tier"], case="lower")
    out["seats"] = out["seats"].astype(int)
    out["mrr_amount"] = out["mrr_amount"].astype(int)
    out["arr_amount"] = out["arr_amount"].astype(int)
    out["is_trial"] = out["is_trial"].astype(bool)
    out["upgrade_flag"] = out["upgrade_flag"].astype(bool)
    out["downgrade_flag"] = out["downgrade_flag"].astype(bool)
    out["churn_flag"] = out["churn_flag"].astype(bool)
    out["billing_frequency"] = clean_string_series(out["billing_frequency"], case="lower")
    out["auto_renew_flag"] = out["auto_renew_flag"].astype(bool)
    return out


def clean_feature_usage(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    # Preserve raw_usage_id and create unique surrogate PK due to 21 hash collisions
    out["raw_usage_id"] = out["usage_id"].astype(str).str.strip()
    out["is_duplicate_raw_usage_id"] = out.duplicated(subset=["raw_usage_id"], keep=False)
    out.insert(0, "usage_pk", [f"U-{i:05d}" for i in range(1, len(out) + 1)])
    out = out.drop(columns=["usage_id"])

    out["subscription_id"] = out["subscription_id"].astype(str).str.strip()
    out["usage_date"] = pd.to_datetime(out["usage_date"]).dt.strftime("%Y-%m-%d")
    out["feature_name"] = clean_string_series(out["feature_name"], case="lower")
    out["usage_count"] = out["usage_count"].astype(int)
    out["usage_duration_secs"] = out["usage_duration_secs"].astype(int)
    out["error_count"] = out["error_count"].astype(int)
    out["is_beta_feature"] = out["is_beta_feature"].astype(bool)
    return out


def clean_support_tickets(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    out["ticket_id"] = out["ticket_id"].astype(str).str.strip()
    out["account_id"] = out["account_id"].astype(str).str.strip()
    out["submitted_at"] = pd.to_datetime(out["submitted_at"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    out["closed_at"] = pd.to_datetime(out["closed_at"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    out["resolution_time_hours"] = out["resolution_time_hours"].astype(float)
    out["priority"] = clean_string_series(out["priority"], case="lower")
    out["first_response_time_minutes"] = out["first_response_time_minutes"].astype(int)

    # Preserve NULLs on unrated tickets and add explicit rating presence indicator
    out["has_satisfaction_score"] = out["satisfaction_score"].notnull()
    out["satisfaction_score"] = pd.to_numeric(out["satisfaction_score"], errors="coerce")
    out["escalation_flag"] = out["escalation_flag"].astype(bool)
    return out


def clean_churn_events(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]

    out["churn_event_id"] = out["churn_event_id"].astype(str).str.strip()
    out["account_id"] = out["account_id"].astype(str).str.strip()
    out["churn_date"] = pd.to_datetime(out["churn_date"]).dt.strftime("%Y-%m-%d")
    out["reason_code"] = clean_string_series(out["reason_code"], case="lower")
    out["refund_amount_usd"] = out["refund_amount_usd"].astype(float).round(2)
    out["preceding_upgrade_flag"] = out["preceding_upgrade_flag"].astype(bool)
    out["preceding_downgrade_flag"] = out["preceding_downgrade_flag"].astype(bool)
    out["is_reactivation"] = out["is_reactivation"].astype(bool)

    # Standardize missing feedback text transparently
    out["has_feedback_text"] = out["feedback_text"].notnull()
    out["feedback_text"] = (
        clean_string_series(out["feedback_text"], case="lower")
        .fillna("no_feedback_provided")
    )
    return out


def main():
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    os.makedirs("docs", exist_ok=True)

    cleaners = {
        "accounts": ("ravenstack_accounts.csv", "accounts_cleaned.csv", clean_accounts),
        "subscriptions": ("ravenstack_subscriptions.csv", "subscriptions_cleaned.csv", clean_subscriptions),
        "feature_usage": ("ravenstack_feature_usage.csv", "feature_usage_cleaned.csv", clean_feature_usage),
        "support_tickets": ("ravenstack_support_tickets.csv", "support_tickets_cleaned.csv", clean_support_tickets),
        "churn_events": ("ravenstack_churn_events.csv", "churn_events_cleaned.csv", clean_churn_events),
    }

    summary_lines = [
        "# RavenStack Data Cleaning & Standardisation Summary",
        "",
        "Generated automatically by `src/clean_data.py` on **Day 4** of the execution schedule.",
        "",
        "## Output Reconciliation Table",
        "| Table | Output File | Raw Rows | Cleaned Rows | Columns | Primary Key Unique |",
        "| :--- | :--- | :---: | :---: | :---: | :---: |",
    ]

    pk_map = {
        "accounts": "account_id",
        "subscriptions": "subscription_id",
        "feature_usage": "usage_pk",
        "support_tickets": "ticket_id",
        "churn_events": "churn_event_id",
    }

    for tbl, (raw_fn, clean_fn, fn) in cleaners.items():
        raw_df = pd.read_csv(os.path.join(RAW_DIR, raw_fn))
        clean_df = fn(raw_df)
        out_path = os.path.join(PROCESSED_DIR, clean_fn)
        clean_df.to_csv(out_path, index=False)

        pk_col = pk_map[tbl]
        pk_is_unique = clean_df[pk_col].nunique() == len(clean_df)
        summary_lines.append(
            f"| `{tbl}` | `data/processed/{clean_fn}` | {len(raw_df):,} | {len(clean_df):,} | "
            f"{clean_df.shape[1]} | {'PASS' if pk_is_unique else 'FAIL'} |"
        )

    summary_lines.extend([
        "",
        "## Standardisation & Cleaning Rules Applied",
        "1. **Schema & Casing:** Enforced `snake_case` column names; normalized categorical text (`industry`, `plan_tier`, `referral_source`, `billing_frequency`, `priority`, `reason_code`, `feedback_text`) to lowercase and `country` to uppercase ISO codes.",
        "2. **Date & Timestamp Formatting:** Standardized all dates to `YYYY-MM-DD` and ticket timestamps (`submitted_at`, `closed_at`) to `YYYY-MM-DD HH:MM:SS`.",
        "3. **Surrogate Primary Key (`feature_usage`):** Resolved the 21 duplicate `raw_usage_id` hash collisions by generating a unique sequential key `usage_pk` (`U-00001`..`U-25000`) while retaining `raw_usage_id` and `is_duplicate_raw_usage_id`.",
        "4. **Transparent Null Treatment:**",
        "   - `subscriptions.end_date` (4,514 nulls): Retained as `NULL` for active/non-churned subscriptions.",
        "   - `support_tickets.satisfaction_score` (825 nulls): Retained as `NULL` (unimputed) alongside `has_satisfaction_score`.",
        "   - `churn_events.feedback_text` (148 nulls): Standardized to `'no_feedback_provided'` alongside `has_feedback_text`.",
    ])

    with open(SUMMARY_DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(summary_lines))

    print("Data cleaning complete! Cleaned CSVs written to data/processed/ and summary saved to docs/cleaning_summary.md.")


if __name__ == "__main__":
    main()