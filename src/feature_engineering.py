import os
import pandas as pd
import numpy as np

PROCESSED_DIR = "data/processed"
DEFINITIONS_DOC = "docs/feature_engineering_definitions.md"
OBSERVATION_END = pd.Timestamp("2024-12-31")


def classify_plan_change(upgrade: pd.Series, downgrade: pd.Series) -> pd.Series:
    conditions = [
        upgrade & downgrade,
        upgrade & ~downgrade,
        ~upgrade & downgrade,
    ]
    choices = ["both_upgrade_and_downgrade", "upgrade_only", "downgrade_only"]
    return pd.Series(np.select(conditions, choices, default="none"), index=upgrade.index)


def engineer_subscriptions(sub: pd.DataFrame) -> pd.DataFrame:
    out = sub.copy()
    start_dt = pd.to_datetime(out["start_date"])
    end_dt = pd.to_datetime(out["end_date"])

    # Effective status combining trial and churn states
    conditions = [
        out["churn_flag"] & out["is_trial"],
        out["churn_flag"] & ~out["is_trial"],
        ~out["churn_flag"] & out["is_trial"],
    ]
    choices = ["churned_trial", "churned_paid", "active_trial"]
    out["effective_status"] = np.select(conditions, choices, default="active_paid")

    # Duration calculation (right-censored at OBSERVATION_END for active subscriptions)
    effective_end = end_dt.fillna(OBSERVATION_END)
    out["is_censored_duration"] = end_dt.isnull()
    out["subscription_duration_days"] = (effective_end - start_dt).dt.days.clip(lower=0)

    # Revenue intensity per seat
    out["mrr_per_seat"] = np.where(out["seats"] > 0, (out["mrr_amount"] / out["seats"]).round(2), 0.0)

    # Mutually exclusive plan change classification
    out["plan_change_type"] = classify_plan_change(out["upgrade_flag"], out["downgrade_flag"])

    # Cohort time buckets
    out["start_month"] = start_dt.dt.to_period("M").astype(str)
    out["start_quarter"] = start_dt.dt.to_period("Q").astype(str)
    return out


def engineer_feature_usage(usg: pd.DataFrame, sub: pd.DataFrame) -> pd.DataFrame:
    out = usg.copy()
    usage_dt = pd.to_datetime(out["usage_date"])

    out["avg_secs_per_use"] = np.where(
        out["usage_count"] > 0,
        (out["usage_duration_secs"] / out["usage_count"]).round(2),
        0.0,
    )
    out["error_rate"] = np.where(
        out["usage_count"] > 0,
        (out["error_count"] / out["usage_count"]).round(4),
        0.0,
    )
    out["has_error"] = out["error_count"] > 0

    # Check alignment with subscription active window
    sub_dates = sub[["subscription_id", "account_id", "start_date", "end_date"]].copy()
    sub_dates["sub_start_dt"] = pd.to_datetime(sub_dates["start_date"])
    sub_dates["sub_end_dt"] = pd.to_datetime(sub_dates["end_date"]).fillna(OBSERVATION_END)

    merged = out[["subscription_id"]].merge(
        sub_dates[["subscription_id", "account_id", "sub_start_dt", "sub_end_dt"]],
        on="subscription_id",
        how="left",
    )
    out["account_id"] = merged["account_id"].values
    out["is_within_sub_window"] = (
        (usage_dt.values >= merged["sub_start_dt"].values)
        & (usage_dt.values <= merged["sub_end_dt"].values)
    )
    out["usage_month"] = usage_dt.dt.to_period("M").astype(str)
    return out


def engineer_support_tickets(tkt: pd.DataFrame) -> pd.DataFrame:
    out = tkt.copy()
    sub_dt = pd.to_datetime(out["submitted_at"])
    cls_dt = pd.to_datetime(out["closed_at"])

    out["turnaround_hours_calc"] = ((cls_dt - sub_dt).dt.total_seconds() / 3600.0).round(2)

    out["resolution_sla_bucket"] = pd.cut(
        out["resolution_time_hours"],
        bins=[-np.inf, 12, 24, 48, np.inf],
        labels=["<=12h", "12-24h", "24-48h", ">48h"],
    ).astype(str)

    out["first_response_sla_bucket"] = pd.cut(
        out["first_response_time_minutes"],
        bins=[-np.inf, 30, 60, 120, np.inf],
        labels=["<=30m", "31-60m", "61-120m", ">120m"],
    ).astype(str)

    # Preserve NaN when satisfaction_score is null
    out["is_low_satisfaction"] = np.where(
        out["satisfaction_score"].isnull(),
        np.nan,
        out["satisfaction_score"] <= 3.0,
    )
    out["submitted_month"] = sub_dt.dt.to_period("M").astype(str)
    return out


def engineer_churn_events(chn: pd.DataFrame) -> pd.DataFrame:
    out = chn.copy()
    churn_dt = pd.to_datetime(out["churn_date"])

    out["net_churn_type"] = np.where(out["is_reactivation"], "reactivation", "churn_loss")
    out["has_refund"] = out["refund_amount_usd"] > 0.0
    out["preceding_change_type"] = classify_plan_change(
        out["preceding_upgrade_flag"], out["preceding_downgrade_flag"]
    )
    out["churn_month"] = churn_dt.dt.to_period("M").astype(str)
    out["churn_quarter"] = churn_dt.dt.to_period("Q").astype(str)
    return out


def engineer_accounts(
    acc: pd.DataFrame,
    sub_feat: pd.DataFrame,
    usg_feat: pd.DataFrame,
    tkt_feat: pd.DataFrame,
    chn_feat: pd.DataFrame,
) -> pd.DataFrame:
    out = acc.copy()
    signup_dt = pd.to_datetime(out["signup_date"])

    out["account_tenure_days"] = (OBSERVATION_END - signup_dt).dt.days.clip(lower=0)
    out["tenure_cohort"] = pd.cut(
        out["account_tenure_days"],
        bins=[-np.inf, 180, 365, 545, np.inf],
        labels=["<6m", "6-12m", "12-18m", "18m+"],
    ).astype(str)
    out["signup_month"] = signup_dt.dt.to_period("M").astype(str)
    out["signup_quarter"] = signup_dt.dt.to_period("Q").astype(str)

    # Safe account-grain rollups for exploratory and account-level segmentation
    sub_agg = (
        sub_feat.groupby("account_id")
        .agg(
            total_subscriptions=("subscription_id", "count"),
            active_subscriptions=("churn_flag", lambda s: (~s).sum()),
            churned_subscriptions=("churn_flag", "sum"),
            active_mrr_total=("mrr_amount", lambda s: s[~sub_feat.loc[s.index, "churn_flag"]].sum()),
            active_arr_total=("arr_amount", lambda s: s[~sub_feat.loc[s.index, "churn_flag"]].sum()),
        )
        .reset_index()
    )

    usg_agg = (
        usg_feat.groupby("account_id")
        .agg(
            total_usage_records=("usage_pk", "count"),
            total_usage_count=("usage_count", "sum"),
            total_error_count=("error_count", "sum"),
        )
        .reset_index()
    )

    tkt_agg = (
        tkt_feat.groupby("account_id")
        .agg(
            total_tickets=("ticket_id", "count"),
            escalated_tickets=("escalation_flag", "sum"),
            avg_resolution_hours=("resolution_time_hours", "mean"),
            avg_satisfaction_score=("satisfaction_score", "mean"),
        )
        .reset_index()
    )
    tkt_agg["avg_resolution_hours"] = tkt_agg["avg_resolution_hours"].round(2)
    tkt_agg["avg_satisfaction_score"] = tkt_agg["avg_satisfaction_score"].round(2)

    chn_agg = (
        chn_feat.groupby("account_id")
        .agg(
            total_churn_records=("churn_event_id", "count"),
            churn_loss_events=("is_reactivation", lambda s: (~s).sum()),
            reactivation_events=("is_reactivation", "sum"),
            total_refund_usd=("refund_amount_usd", "sum"),
        )
        .reset_index()
    )

    for agg_df in [sub_agg, usg_agg, tkt_agg, chn_agg]:
        out = out.merge(agg_df, on="account_id", how="left")

    zero_fill_cols = [
        "total_subscriptions",
        "active_subscriptions",
        "churned_subscriptions",
        "active_mrr_total",
        "active_arr_total",
        "total_usage_records",
        "total_usage_count",
        "total_error_count",
        "total_tickets",
        "escalated_tickets",
        "total_churn_records",
        "churn_loss_events",
        "reactivation_events",
        "total_refund_usd",
    ]
    for col in zero_fill_cols:
        if col == "total_refund_usd":
            out[col] = out[col].fillna(0.0).round(2)
        else:
            out[col] = out[col].fillna(0).astype(int)

    return out


def main():
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    os.makedirs("docs", exist_ok=True)

    acc = pd.read_csv(os.path.join(PROCESSED_DIR, "accounts_cleaned.csv"))
    sub = pd.read_csv(os.path.join(PROCESSED_DIR, "subscriptions_cleaned.csv"))
    usg = pd.read_csv(os.path.join(PROCESSED_DIR, "feature_usage_cleaned.csv"))
    tkt = pd.read_csv(os.path.join(PROCESSED_DIR, "support_tickets_cleaned.csv"))
    chn = pd.read_csv(os.path.join(PROCESSED_DIR, "churn_events_cleaned.csv"))

    sub_feat = engineer_subscriptions(sub)
    usg_feat = engineer_feature_usage(usg, sub)
    tkt_feat = engineer_support_tickets(tkt)
    chn_feat = engineer_churn_events(chn)
    acc_feat = engineer_accounts(acc, sub_feat, usg_feat, tkt_feat, chn_feat)

    outputs = {
        "accounts": ("accounts_features.csv", acc_feat),
        "subscriptions": ("subscriptions_features.csv", sub_feat),
        "feature_usage": ("feature_usage_features.csv", usg_feat),
        "support_tickets": ("support_tickets_features.csv", tkt_feat),
        "churn_events": ("churn_events_features.csv", chn_feat),
    }

    doc_lines = [
        "# RavenStack Feature Engineering & Analytical Transformations",
        "",
        "Generated automatically by `src/feature_engineering.py` on **Day 5** of the execution schedule.",
        f"- **Observation Cutoff Date:** `{OBSERVATION_END.strftime('%Y-%m-%d')}` (maximum activity date across all 5 tables).",
        "",
        "## Engineered Dataset Summary",
        "| Table | Output File | Rows | Total Columns | New Engineered Columns |",
        "| :--- | :--- | :---: | :---: | :---: |",
    ]

    base_cols = {
        "accounts": acc.shape[1],
        "subscriptions": sub.shape[1],
        "feature_usage": usg.shape[1],
        "support_tickets": tkt.shape[1],
        "churn_events": chn.shape[1],
    }

    for tbl, (fn, df) in outputs.items():
        df.to_csv(os.path.join(PROCESSED_DIR, fn), index=False)
        added = df.shape[1] - base_cols[tbl]
        doc_lines.append(
            f"| `{tbl}` | `data/processed/{fn}` | {len(df):,} | {df.shape[1]} | +{added} |"
        )

    doc_lines.extend([
        "",
        "## Analytical Feature Definitions",
        "",
        "### 1. `subscriptions_features.csv`",
        "- `effective_status`: Combines `churn_flag` and `is_trial` into `active_paid`, `active_trial`, `churned_paid`, or `churned_trial`.",
        "- `subscription_duration_days`: Elapsed days from `start_date` to `end_date` (or `2024-12-31` if still active).",
        "- `is_censored_duration`: `True` when `end_date` is null (right-censored active subscription).",
        "- `mrr_per_seat`: `mrr_amount / seats` (`0.0` for `$0` trial subscriptions).",
        "- `plan_change_type`: Resolves overlapping upgrade/downgrade flags into `upgrade_only`, `downgrade_only`, `both_upgrade_and_downgrade`, or `none`.",
        "- `start_month` / `start_quarter`: ISO year-month and year-quarter cohorts from `start_date`.",
        "",
        "### 2. `feature_usage_features.csv`",
        "- `avg_secs_per_use`: `usage_duration_secs / usage_count` (`0.0` when `usage_count == 0`).",
        "- `error_rate`: `error_count / usage_count` (`0.0` when `usage_count == 0`).",
        "- `has_error`: Boolean flag (`error_count > 0`).",
        "- `account_id`: Denormalized foreign key mapped via `subscription_id` for direct account-level rollups.",
        "- `is_within_sub_window`: Flags whether `usage_date` falls within the parent subscription's `[start_date, end_date]` window.",
        "- `usage_month`: ISO year-month from `usage_date`.",
        "",
        "### 3. `support_tickets_features.csv`",
        "- `turnaround_hours_calc`: Exact timestamp delta `(closed_at - submitted_at)` in hours.",
        "- `resolution_sla_bucket`: Categorizes `resolution_time_hours` into `<=12h`, `12-24h`, `24-48h`, or `>48h`.",
        "- `first_response_sla_bucket`: Categorizes `first_response_time_minutes` into `<=30m`, `31-60m`, `61-120m`, or `>120m`.",
        "- `is_low_satisfaction`: `True` if `satisfaction_score <= 3.0`, `False` if `> 3.0`, and `NaN` if unrated.",
        "- `submitted_month`: ISO year-month from `submitted_at`.",
        "",
        "### 4. `churn_events_features.csv`",
        "- `net_churn_type`: Distinguishes `reactivation` (`is_reactivation = True`) from `churn_loss` (`is_reactivation = False`).",
        "- `has_refund`: Boolean flag (`refund_amount_usd > 0`).",
        "- `preceding_change_type`: Categorizes preceding upgrade/downgrade flags into `upgrade_only`, `downgrade_only`, `both_upgrade_and_downgrade`, or `none`.",
        "- `churn_month` / `churn_quarter`: ISO year-month and year-quarter from `churn_date`.",
        "",
        "### 5. `accounts_features.csv`",
        "- `account_tenure_days` & `tenure_cohort`: Days since `signup_date` as of `2024-12-31`, bucketed into `<6m`, `6-12m`, `12-18m`, and `18m+`.",
        "- `signup_month` / `signup_quarter`: Acquisition cohort periods.",
        "- Account-grain rollups: `total_subscriptions`, `active_subscriptions`, `churned_subscriptions`, `active_mrr_total`, `active_arr_total`, `total_usage_records`, `total_usage_count`, `total_error_count`, `total_tickets`, `escalated_tickets`, `avg_resolution_hours`, `avg_satisfaction_score`, `total_churn_records`, `churn_loss_events`, `reactivation_events`, and `total_refund_usd`.",
    ])

    with open(DEFINITIONS_DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(doc_lines))

    print("Feature engineering complete! Engineered CSVs saved to data/processed/ and definitions written to docs/feature_engineering_definitions.md.")


if __name__ == "__main__":
    main()