import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

PROCESSED_DIR = "data/processed"
FIG_DIR = "reports/figures"
INSIGHTS_DOC = "docs/eda_product_support_churn_insights.md"

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 140


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    os.makedirs("docs", exist_ok=True)

    acc = pd.read_csv(os.path.join(PROCESSED_DIR, "accounts_features.csv"))
    usg = pd.read_csv(os.path.join(PROCESSED_DIR, "feature_usage_features.csv"))
    tkt = pd.read_csv(os.path.join(PROCESSED_DIR, "support_tickets_features.csv"))
    chn = pd.read_csv(os.path.join(PROCESSED_DIR, "churn_events_features.csv"))

    # ---------------------------------------------------------
    # FIGURE 1: Product Feature Adoption & Beta Usage
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.2))

    top_features = (
        usg.groupby("feature_name")
        .agg(
            total_uses=("usage_count", "sum"),
            unique_accounts=("account_id", "nunique"),
        )
        .sort_values("total_uses", ascending=False)
        .head(12)
        .reset_index()
    )

    sns.barplot(
        data=top_features,
        x="total_uses",
        y="feature_name",
        ax=axes[0],
        color="#2b5c8f",
    )
    axes[0].set_title("Top 12 Features by Total Usage Count", fontweight="bold")
    axes[0].set_xlabel("Total Usage Count")
    axes[0].set_ylabel("Feature Name")

    beta_summary = (
        usg.groupby("is_beta_feature")
        .agg(
            records=("usage_pk", "count"),
            avg_usage_count=("usage_count", "mean"),
            avg_error_rate=("error_rate", "mean"),
        )
        .reset_index()
    )
    beta_summary["feature_type"] = np.where(
        beta_summary["is_beta_feature"], "Beta Features", "Core (GA) Features"
    )

    sns.barplot(
        data=beta_summary,
        x="feature_type",
        y="avg_error_rate",
        ax=axes[1],
        palette=["#388e3c", "#e67e22"],
        hue="feature_type",
        legend=False,
    )
    axes[1].set_title("Mean Error Rate: Core vs. Beta Features", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Mean Error Rate (Errors / Use)")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "day7_feature_beta_usage.png"), bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------
    # FIGURE 2: Support Volume, Resolution SLA & Satisfaction
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

    prio_order = ["low", "medium", "high", "urgent"]
    sns.countplot(
        data=tkt,
        x="priority",
        hue="escalation_flag",
        order=prio_order,
        ax=axes[0],
    )
    axes[0].set_title("Support Tickets by Priority & Escalation", fontweight="bold")
    axes[0].set_xlabel("Ticket Priority")
    axes[0].set_ylabel("Ticket Count")

    sns.boxplot(
        data=tkt,
        x="priority",
        y="resolution_time_hours",
        order=prio_order,
        ax=axes[1],
        palette="Set2",
        hue="priority",
        legend=False,
    )
    axes[1].set_title("Resolution Time (Hours) by Priority", fontweight="bold")
    axes[1].set_xlabel("Ticket Priority")
    axes[1].set_ylabel("Resolution Time (Hours)")

    rated_tkt = tkt.dropna(subset=["satisfaction_score"])
    sat_counts = rated_tkt["satisfaction_score"].value_counts().sort_index()
    sns.barplot(
        x=[f"{int(k)}.0" for k in sat_counts.index],
        y=sat_counts.values,
        ax=axes[2],
        color="#4a6fe3",
    )
    axes[2].set_title(f"CSAT Score Distribution (n={len(rated_tkt):,} Rated)", fontweight="bold")
    axes[2].set_xlabel("Satisfaction Score (1–5)")
    axes[2].set_ylabel("Ticket Count")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "day7_support_analytics.png"), bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------
    # FIGURE 3: Churn Reasons, Feedback & Reactivations
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.0))

    reason_counts = chn["reason_code"].value_counts()
    sns.barplot(
        x=reason_counts.values,
        y=reason_counts.index,
        ax=axes[0],
        color="#c0392b",
    )
    axes[0].set_title("Churn Events by Reason Code (n=600)", fontweight="bold")
    axes[0].set_xlabel("Event Count")
    axes[0].set_ylabel("Reason Code")

    monthly_churn = (
        chn.groupby(["churn_month", "net_churn_type"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
        .sort_values("churn_month")
    )
    axes[1].plot(
        monthly_churn["churn_month"],
        monthly_churn.get("churn_loss", 0),
        marker="o",
        label="Churn Loss Events",
        color="#c0392b",
    )
    axes[1].plot(
        monthly_churn["churn_month"],
        monthly_churn.get("reactivation", 0),
        marker="s",
        linestyle="--",
        label="Reactivation Events",
        color="#27ae60",
    )
    axes[1].set_title("Monthly Churn Losses vs. Reactivations", fontweight="bold")
    axes[1].set_xlabel("Month")
    axes[1].set_ylabel("Event Count")
    axes[1].tick_params(axis="x", rotation=45)
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "day7_churn_reactivations.png"), bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------
    # FIGURE 4: Account Engagement & Support vs. Account Churn
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

    acc["account_status"] = np.where(acc["churn_flag"], "Churned Account", "Active Account")

    sns.boxplot(
        data=acc,
        x="account_status",
        y="total_usage_count",
        ax=axes[0],
        palette=["#2b5c8f", "#c0392b"],
        hue="account_status",
        legend=False,
    )
    axes[0].set_title("Total Feature Uses: Active vs. Churned", fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Total Usage Count")

    sns.boxplot(
        data=acc,
        x="account_status",
        y="total_tickets",
        ax=axes[1],
        palette=["#2b5c8f", "#c0392b"],
        hue="account_status",
        legend=False,
    )
    axes[1].set_title("Support Tickets: Active vs. Churned", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Total Support Tickets")

    churn_by_tier = (
        acc.groupby("plan_tier")["churn_flag"]
        .agg(["count", "sum", "mean"])
        .reindex(["basic", "pro", "enterprise"])
        .reset_index()
    )
    churn_by_tier["churn_pct"] = churn_by_tier["mean"] * 100
    sns.barplot(
        data=churn_by_tier,
        x="plan_tier",
        y="churn_pct",
        ax=axes[2],
        color="#8e44ad",
    )
    axes[2].set_title("Account Churn Rate (%) by Account Plan Tier", fontweight="bold")
    axes[2].set_xlabel("Account Plan Tier")
    axes[2].set_ylabel("Account Churn Rate (%)")

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "day7_engagement_churn_comparison.png"), bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------
    # Compile Quantitative Metrics & SQL Questions Report
    # ---------------------------------------------------------
    total_usage_events = len(usg)
    total_uses_sum = usg["usage_count"].sum()
    total_duration_hrs = usg["usage_duration_secs"].sum() / 3600.0
    beta_records = usg["is_beta_feature"].sum()
    beta_pct = (beta_records / total_usage_events) * 100
    beta_features_cnt = usg.loc[usg["is_beta_feature"], "feature_name"].nunique()
    core_features_cnt = usg.loc[~usg["is_beta_feature"], "feature_name"].nunique()
    core_err_rate = usg.loc[~usg["is_beta_feature"], "error_rate"].mean()
    beta_err_rate = usg.loc[usg["is_beta_feature"], "error_rate"].mean()

    total_tickets = len(tkt)
    escalated_cnt = tkt["escalation_flag"].sum()
    escalated_pct = (escalated_cnt / total_tickets) * 100
    avg_res_hrs = tkt["resolution_time_hours"].mean()
    med_res_hrs = tkt["resolution_time_hours"].median()
    avg_first_resp = tkt["first_response_time_minutes"].mean()
    rated_cnt = tkt["satisfaction_score"].notnull().sum()
    avg_csat = tkt["satisfaction_score"].mean()

    total_churn_events = len(chn)
    reactivations = chn["is_reactivation"].sum()
    churn_losses = total_churn_events - reactivations
    total_refunds = chn["refund_amount_usd"].sum()
    refund_events = (chn["refund_amount_usd"] > 0).sum()

    acc_active_df = acc[~acc["churn_flag"]]
    acc_churn_df = acc[acc["churn_flag"]]

    lines = [
        "# Day 7 EDA: Product Engagement, Support & Churn Insights",
        "",
        "Generated automatically by `src/eda_product_support_churn.py` from engineered feature tables.",
        "",
        "## 1. Product Adoption & Beta Feature Telemetry",
        f"- **Total Usage Logs:** {total_usage_events:,} records representing **{total_uses_sum:,}** total feature executions and **{total_duration_hrs:,.1f}** active usage hours.",
        f"- **Feature Catalog Breadth:** {usg['feature_name'].nunique()} distinct features ({core_features_cnt} Core/GA, {beta_features_cnt} Beta).",
        f"- **Beta Usage Share:** {beta_records:,} usage records ({beta_pct:.2f}% of logs) involve Beta features.",
        f"- **Error Rate Comparison:** Core features average `{core_err_rate:.4f}` errors/use vs. Beta features at `{beta_err_rate:.4f}` errors/use.",
        "",
        "## 2. Support Volume, SLA Resolution & Customer Satisfaction",
        f"- **Total Support Tickets:** {total_tickets:,} across {tkt['account_id'].nunique()} unique accounts (98.4% of all accounts).",
        f"- **Escalation Rate:** {escalated_cnt:,} escalated tickets ({escalated_pct:.2f}%).",
        f"- **Turnaround Metrics:** Mean resolution time = **{avg_res_hrs:.2f} hours** (Median: {med_res_hrs:.1f}h); Mean first response = **{avg_first_resp:.1f} minutes**.",
        f"- **Customer Satisfaction (CSAT):** Rated on {rated_cnt:,} tickets ({(rated_cnt/total_tickets)*100:.1f}% response rate) with mean score **{avg_csat:.2f} / 5.00**.",
        "",
        "### Support Breakdown by Priority",
        "| Priority | Tickets | Escalated | Escalation % | Avg Resolution (h) | Avg 1st Response (m) | Avg CSAT (Rated) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for prio in prio_order:
        sub_t = tkt[tkt["priority"] == prio]
        esc_p = (sub_t["escalation_flag"].sum() / len(sub_t)) * 100
        lines.append(
            f"| `{prio}` | {len(sub_t):,} | {sub_t['escalation_flag'].sum():,} | {esc_p:.1f}% | "
            f"{sub_t['resolution_time_hours'].mean():.2f} | {sub_t['first_response_time_minutes'].mean():.1f} | "
            f"{sub_t['satisfaction_score'].mean():.2f} |"
        )

    lines.extend([
        "",
        "## 3. Churn Events, Reasons & Reactivations",
        f"- **Total Churn Event Records:** {total_churn_events:,} across {chn['account_id'].nunique()} unique accounts.",
        f"- **Loss vs. Reactivation Split:** **{churn_losses:,}** churn loss events ({(churn_losses/total_churn_events)*100:.1f}%) vs. **{reactivations:,}** reactivation events ({(reactivations/total_churn_events)*100:.1f}%).",
        f"- **Current Account-Level Churn:** {acc['churn_flag'].sum()} of {len(acc)} accounts ({(acc['churn_flag'].mean()*100):.1f}%) currently have `accounts.churn_flag = True`.",
        f"- **Refund Exposure:** {refund_events:,} events issued refunds totaling **${total_refunds:,.2f}** (mean `${chn.loc[chn['refund_amount_usd']>0, 'refund_amount_usd'].mean():,.2f}` per refunded event).",
        "",
        "### Churn Events by Reason Code",
        "| Reason Code | Events | Share % | Reactivations | Refund Total ($) |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])

    for reason, grp in chn.groupby("reason_code"):
        share = (len(grp) / total_churn_events) * 100
        lines.append(
            f"| `{reason}` | {len(grp):,} | {share:.1f}% | {grp['is_reactivation'].sum():,} | "
            f"${grp['refund_amount_usd'].sum():,.2f} |"
        )

    lines.extend([
        "",
        "## 4. Active vs. Churned Account Behavioral Comparison",
        "| Metric (Account Grain) | Active Accounts (n=390) | Churned Accounts (n=110) |",
        "| :--- | :---: | :---: |",
        f"| Avg Total Subscriptions | {acc_active_df['total_subscriptions'].mean():.2f} | {acc_churn_df['total_subscriptions'].mean():.2f} |",
        f"| Avg Feature Usage Count | {acc_active_df['total_usage_count'].mean():.1f} | {acc_churn_df['total_usage_count'].mean():.1f} |",
        f"| Avg Error Count | {acc_active_df['total_error_count'].mean():.2f} | {acc_churn_df['total_error_count'].mean():.2f} |",
        f"| Avg Support Tickets | {acc_active_df['total_tickets'].mean():.2f} | {acc_churn_df['total_tickets'].mean():.2f} |",
        f"| Avg Escalated Tickets | {acc_active_df['escalated_tickets'].mean():.2f} | {acc_churn_df['escalated_tickets'].mean():.2f} |",
        f"| Avg CSAT Score | {acc_active_df['avg_satisfaction_score'].mean():.2f} | {acc_churn_df['avg_satisfaction_score'].mean():.2f} |",
        "",
        "## 5. Data-Backed Questions for PostgreSQL Analysis (Days 10–13)",
        "1. **MRR Retention & Cohort Decay:** What is the 3-, 6-, and 12-month subscription and account retention rate by `signup_quarter` and initial `plan_tier`?",
        "2. **Support Escalation & Churn Correlation:** Do accounts with >=2 escalated tickets or CSAT <= 3.0 exhibit significantly higher churn event frequency and refund rates in SQL window analyses?",
        "3. **Beta Feature Stickiness vs. Friction:** Which specific features (`feature_1`..`feature_40`) correlate with higher active MRR retention, and do high error rates in beta features precede subscription downgrades or churn events?",
        "4. **Reactivation Recovery Economics:** Of the 61 reactivation events, how many accounts currently remain active (`accounts.churn_flag = False`), and what is their current active MRR contribution?",
        "5. **Enterprise Concentration Risk:** Since Enterprise accounts represent 74.3% of Active MRR ($7.55M), which Enterprise accounts show warning signals (recent support escalations, declining usage, or `auto_renew_flag = False`)?",
        "",
        "## 6. Visual Outputs Saved",
        "- `reports/figures/day7_feature_beta_usage.png`",
        "- `reports/figures/day7_support_analytics.png`",
        "- `reports/figures/day7_churn_reactivations.png`",
        "- `reports/figures/day7_engagement_churn_comparison.png`",
    ])

    with open(INSIGHTS_DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("Day 7 Product, Support & Churn EDA complete! Charts saved to reports/figures/ and insights written to docs/eda_product_support_churn_insights.md.")


if __name__ == "__main__":
    main()