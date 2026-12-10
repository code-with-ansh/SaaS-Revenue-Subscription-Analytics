import os
import pandas as pd
import numpy as np

RAW_DIR = "data/raw"
OUTPUT_REPORT = "docs/integrity_audit_report.md"


def load_tables():
    return {
        "accounts": pd.read_csv(os.path.join(RAW_DIR, "ravenstack_accounts.csv")),
        "subscriptions": pd.read_csv(os.path.join(RAW_DIR, "ravenstack_subscriptions.csv")),
        "feature_usage": pd.read_csv(os.path.join(RAW_DIR, "ravenstack_feature_usage.csv")),
        "support_tickets": pd.read_csv(os.path.join(RAW_DIR, "ravenstack_support_tickets.csv")),
        "churn_events": pd.read_csv(os.path.join(RAW_DIR, "ravenstack_churn_events.csv")),
    }


def main():
    os.makedirs("docs", exist_ok=True)
    dfs = load_tables()
    acc = dfs["accounts"].copy()
    sub = dfs["subscriptions"].copy()
    usg = dfs["feature_usage"].copy()
    tkt = dfs["support_tickets"].copy()
    chn = dfs["churn_events"].copy()

    # Parse dates for temporal checks
    acc["signup_dt"] = pd.to_datetime(acc["signup_date"])
    sub["start_dt"] = pd.to_datetime(sub["start_date"])
    sub["end_dt"] = pd.to_datetime(sub["end_date"])
    usg["usage_dt"] = pd.to_datetime(usg["usage_date"])
    tkt["submitted_dt"] = pd.to_datetime(tkt["submitted_at"])
    tkt["closed_dt"] = pd.to_datetime(tkt["closed_at"])
    chn["churn_dt"] = pd.to_datetime(chn["churn_date"])

    lines = [
        "# RavenStack Data Integrity & Consistency Audit",
        "",
        "Generated automatically by `src/integrity_audit.py` on **Day 3** of the execution schedule.",
        "",
        "## 1. Primary Key Uniqueness Audit",
        "| Table | Primary Key | Total Rows | Unique Keys | Duplicate Keys | Status |",
        "| :--- | :--- | :---: | :---: | :---: | :---: |",
    ]

    pk_checks = [
        ("accounts", acc, "account_id"),
        ("subscriptions", sub, "subscription_id"),
        ("feature_usage", usg, "usage_id"),
        ("support_tickets", tkt, "ticket_id"),
        ("churn_events", chn, "churn_event_id"),
    ]

    for tbl, df, pk in pk_checks:
        total = len(df)
        uniq = df[pk].nunique(dropna=False)
        dups = total - uniq
        status = "PASS" if dups == 0 else f"EXCEPTION ({dups} duplicate IDs)"
        lines.append(f"| `{tbl}` | `{pk}` | {total:,} | {uniq:,} | {dups:,} | {status} |")

    lines.append("")

    # Inspect duplicate usage_id records in detail
    dup_usage_ids = usg[usg.duplicated(subset=["usage_id"], keep=False)].sort_values("usage_id")
    lines.append(f"### Duplicate `usage_id` Inspection ({len(dup_usage_ids)} rows across {dup_usage_ids['usage_id'].nunique()} IDs)")
    if not dup_usage_ids.empty:
        lines.append("Sample conflicting rows sharing the same `usage_id`:")
        lines.append("")
        lines.append("| `usage_id` | `subscription_id` | `usage_date` | `feature_name` | `usage_count` | `usage_duration_secs` | `error_count` |")
        lines.append("| :--- | :--- | :--- | :--- | :---: | :---: | :---: |")
        for _, r in dup_usage_ids.head(10).iterrows():
            lines.append(
                f"| `{r['usage_id']}` | `{r['subscription_id']}` | `{r['usage_date']}` | `{r['feature_name']}` | "
                f"{r['usage_count']} | {r['usage_duration_secs']} | {r['error_count']} |"
            )
    lines.append("")

    # 2. Foreign Key & Orphan Record Audit
    lines.append("## 2. Foreign Key & Orphan Record Audit")
    lines.append("| Child Table | Foreign Key | Parent Table | Total Rows | Orphan Rows | Status |")
    lines.append("| :--- | :--- | :--- | :---: | :---: | :---: |")

    fk_checks = [
        ("subscriptions", sub, "account_id", "accounts", acc),
        ("feature_usage", usg, "subscription_id", "subscriptions", sub),
        ("support_tickets", tkt, "account_id", "accounts", acc),
        ("churn_events", chn, "account_id", "accounts", acc),
    ]

    for c_tbl, c_df, fk, p_tbl, p_df in fk_checks:
        orphans = (~c_df[fk].isin(p_df[fk])).sum()
        status = "PASS" if orphans == 0 else f"FAIL ({orphans} orphans)"
        lines.append(f"| `{c_tbl}` | `{fk}` | `{p_tbl}` | {len(c_df):,} | {orphans:,} | {status} |")

    lines.append("")

    # 3. Temporal & Date Logic Audit
    lines.append("## 3. Temporal & Date Logic Audit")
    lines.append("| Check Description | Violations | Total Checked | Status |")
    lines.append("| :--- | :---: | :---: | :---: |")

    sub_acc = sub.merge(acc[["account_id", "signup_dt"]], on="account_id", how="left")
    sub_before_signup = (sub_acc["start_dt"] < sub_acc["signup_dt"]).sum()

    sub_with_end = sub.dropna(subset=["end_dt"])
    end_before_start = (sub_with_end["end_dt"] < sub_with_end["start_dt"]).sum()

    usg_sub = usg.merge(sub[["subscription_id", "start_dt", "end_dt"]], on="subscription_id", how="left")
    usg_before_sub = (usg_sub["usage_dt"] < usg_sub["start_dt"]).sum()
    usg_after_sub = (usg_sub["end_dt"].notnull() & (usg_sub["usage_dt"] > usg_sub["end_dt"])).sum()

    tkt_closed_before_sub = (tkt["closed_dt"] < tkt["submitted_dt"]).sum()
    calc_res_hours = (tkt["closed_dt"] - tkt["submitted_dt"]).dt.total_seconds() / 3600.0
    res_mismatch = (np.abs(calc_res_hours - tkt["resolution_time_hours"]) > 24.0).sum()

    chn_acc = chn.merge(acc[["account_id", "signup_dt"]], on="account_id", how="left")
    chn_before_signup = (chn_acc["churn_dt"] < chn_acc["signup_dt"]).sum()

    date_checks = [
        ("Subscription `start_date` < Account `signup_date`", sub_before_signup, len(sub)),
        ("Subscription `end_date` < Subscription `start_date`", end_before_start, len(sub_with_end)),
        ("Feature `usage_date` < Subscription `start_date`", usg_before_sub, len(usg)),
        ("Feature `usage_date` > Subscription `end_date`", usg_after_sub, len(usg)),
        ("Ticket `closed_at` < Ticket `submitted_at`", tkt_closed_before_sub, len(tkt)),
        ("Ticket `closed_at - submitted_at` differs from `resolution_time_hours` by >24h", res_mismatch, len(tkt)),
        ("Churn `churn_date` < Account `signup_date`", chn_before_signup, len(chn)),
    ]

    for desc, viol, tot in date_checks:
        st = "PASS" if viol == 0 else f"EXCEPTION ({viol:,})"
        lines.append(f"| {desc} | {viol:,} | {tot:,} | {st} |")

    lines.append("")

    # 4. Business Rules & Cross-Table Consistency
    lines.append("## 4. Business Rules & Cross-Table Consistency")
    lines.append("| Rule / Cross-Table Check | Violating Rows | Notes |")
    lines.append("| :--- | :---: | :--- |")

    arr_mismatch = (sub["arr_amount"] != sub["mrr_amount"] * 12).sum()
    trial_nonzero_mrr = ((sub["is_trial"]) & (sub["mrr_amount"] > 0)).sum()
    nontrial_zero_mrr = ((~sub["is_trial"]) & (sub["mrr_amount"] == 0)).sum()
    end_vs_churn_mismatch = (sub["end_date"].notnull() != sub["churn_flag"]).sum()
    both_upg_dng_sub = (sub["upgrade_flag"] & sub["downgrade_flag"]).sum()
    both_upg_dng_chn = (chn["preceding_upgrade_flag"] & chn["preceding_downgrade_flag"]).sum()
    neg_usage = ((usg["usage_count"] < 0) | (usg["usage_duration_secs"] < 0) | (usg["error_count"] < 0)).sum()
    zero_count_pos_dur = ((usg["usage_count"] == 0) & (usg["usage_duration_secs"] > 0)).sum()

    # Cross-table account churn alignment
    acc_churn_true = set(acc.loc[acc["churn_flag"], "account_id"])
    chn_event_accs = set(chn["account_id"])
    acc_flagged_no_event = len(acc_churn_true - chn_event_accs)
    event_acc_not_flagged = len(chn_event_accs - acc_churn_true)

    biz_checks = [
        ("`arr_amount == mrr_amount * 12` in `subscriptions`", arr_mismatch, "Verifies annualised normalisation"),
        ("Trial subscription (`is_trial=True`) has `mrr_amount > 0`", trial_nonzero_mrr, "Trials should be $0 MRR"),
        ("Non-trial subscription (`is_trial=False`) has `mrr_amount == 0`", nontrial_zero_mrr, "Checks unexpected $0 paid plans"),
        ("`end_date` presence matches `subscriptions.churn_flag`", end_vs_churn_mismatch, "Both had 486 non-null/True in Day 2"),
        ("Both `upgrade_flag` & `downgrade_flag` True on same subscription", both_upg_dng_sub, "Checks mutually exclusive flags"),
        ("Both `preceding_upgrade_flag` & `preceding_downgrade_flag` True in `churn_events`", both_upg_dng_chn, "Checks churn event flags"),
        ("`usage_count == 0` while `usage_duration_secs > 0`", zero_count_pos_dur, "Checks zero-event duration anomalies"),
        ("Accounts with `accounts.churn_flag=True` missing from `churn_events`", acc_flagged_no_event, f"{len(acc_churn_true)} accounts flagged True"),
        ("Accounts in `churn_events` with `accounts.churn_flag=False`", event_acc_not_flagged, "Includes reactivated or historical churners"),
    ]

    for desc, viol, note in biz_checks:
        lines.append(f"| {desc} | {viol:,} | {note} |")

    lines.append("")
    lines.append("## 5. Summary of Documented Exceptions for Day 4 Cleaning")
    lines.append("- Populate after reviewing the audit output above before running Day 4 standardization.")

    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Integrity audit complete! Report saved to {OUTPUT_REPORT}.")


if __name__ == "__main__":
    main()