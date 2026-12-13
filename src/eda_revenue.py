import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

PROCESSED_DIR = "data/processed"
FIG_DIR = "reports/figures"
INSIGHTS_DOC = "docs/eda_revenue_insights.md"

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 140


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    os.makedirs("docs", exist_ok=True)

    acc = pd.read_csv(os.path.join(PROCESSED_DIR, "accounts_features.csv"))
    sub = pd.read_csv(os.path.join(PROCESSED_DIR, "subscriptions_features.csv"))

    # Separate active paid, active trial, and churned subscriptions per analytical guardrails
    active_paid = sub[sub["effective_status"] == "active_paid"].copy()
    active_all = sub[~sub["churn_flag"]].copy()

    # ---------------------------------------------------------
    # FIGURE 1: Customer Account Mix (Industry, Country, Referral)
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

    ind_counts = acc["industry"].value_counts()
    sns.barplot(x=ind_counts.values, y=ind_counts.index, ax=axes[0], color="#2b5c8f")
    axes[0].set_title("Accounts by Industry (n=500)", fontweight="bold")
    axes[0].set_xlabel("Account Count")
    axes[0].set_ylabel("")

    ctry_counts = acc["country"].value_counts()
    sns.barplot(x=ctry_counts.index, y=ctry_counts.values, ax=axes[1], color="#388e3c")
    axes[1].set_title("Accounts by Country", fontweight="bold")
    axes[1].set_xlabel("Country")
    axes[1].set_ylabel("Account Count")

    ref_counts = acc["referral_source"].value_counts()
    sns.barplot(x=ref_counts.values, y=ref_counts.index, ax=axes[2], color="#e67e22")
    axes[2].set_title("Accounts by Referral Source", fontweight="bold")
    axes[2].set_xlabel("Account Count")
    axes[2].set_ylabel("")

    plt.tight_layout()
    fig1_path = os.path.join(FIG_DIR, "day6_account_mix.png")
    plt.savefig(fig1_path, bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------
    # FIGURE 2: Subscription Status, Plan Tier & Billing Frequency
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

    status_counts = sub["effective_status"].value_counts()
    sns.barplot(x=status_counts.index, y=status_counts.values, ax=axes[0], color="#4a6fe3")
    axes[0].set_title("Subscriptions by Effective Status (n=5,000)", fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Subscription Count")
    axes[0].tick_params(axis="x", rotation=20)

    tier_order = ["basic", "pro", "enterprise"]
    sns.countplot(
        data=active_paid,
        x="plan_tier",
        hue="billing_frequency",
        order=tier_order,
        ax=axes[1],
    )
    axes[1].set_title("Active Paid Plans by Tier & Billing", fontweight="bold")
    axes[1].set_xlabel("Plan Tier")
    axes[1].set_ylabel("Active Paid Subscriptions")

    mrr_by_tier = (
        active_paid.groupby(["plan_tier", "billing_frequency"])["mrr_amount"]
        .sum()
        .reset_index()
    )
    sns.barplot(
        data=mrr_by_tier,
        x="plan_tier",
        y="mrr_amount",
        hue="billing_frequency",
        order=tier_order,
        ax=axes[2],
    )
    axes[2].set_title("Active Paid MRR ($) by Tier & Billing", fontweight="bold")
    axes[2].set_xlabel("Plan Tier")
    axes[2].set_ylabel("Total Active MRR ($)")

    plt.tight_layout()
    fig2_path = os.path.join(FIG_DIR, "day6_plan_billing_mix.png")
    plt.savefig(fig2_path, bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------
    # FIGURE 3: MRR & Seat Distributions (Active Paid Subscriptions)
    # ---------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.8))

    sns.boxplot(
        data=active_paid,
        x="plan_tier",
        y="mrr_amount",
        order=tier_order,
        ax=axes[0],
        palette="Set2",
        hue="plan_tier",
        legend=False,
    )
    axes[0].set_title("Active Paid MRR Distribution by Plan Tier", fontweight="bold")
    axes[0].set_xlabel("Plan Tier")
    axes[0].set_ylabel("Monthly Recurring Revenue ($)")

    sns.histplot(active_paid["seats"], bins=30, kde=True, ax=axes[1], color="#2b5c8f")
    axes[1].set_title("Seat Count Distribution (Active Paid)", fontweight="bold")
    axes[1].set_xlabel("Seats per Subscription")
    axes[1].set_ylabel("Frequency")

    plt.tight_layout()
    fig3_path = os.path.join(FIG_DIR, "day6_mrr_seat_distributions.png")
    plt.savefig(fig3_path, bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------
    # FIGURE 4: Monthly New Subscriptions & New MRR Added Trend
    # ---------------------------------------------------------
    monthly_new = (
        sub.groupby("start_month")
        .agg(
            total_started=("subscription_id", "count"),
            paid_started=("is_trial", lambda s: (~s).sum()),
            trial_started=("is_trial", "sum"),
            new_mrr_added=("mrr_amount", "sum"),
        )
        .reset_index()
        .sort_values("start_month")
    )

    fig, axes = plt.subplots(2, 1, figsize=(14, 7.5), sharex=True)

    axes[0].plot(
        monthly_new["start_month"],
        monthly_new["paid_started"],
        marker="o",
        label="Paid Subscriptions Started",
        color="#2b5c8f",
    )
    axes[0].plot(
        monthly_new["start_month"],
        monthly_new["trial_started"],
        marker="s",
        linestyle="--",
        label="Trial Subscriptions Started",
        color="#e67e22",
    )
    axes[0].set_title("Monthly Subscription Starts (2023-01 to 2024-12)", fontweight="bold")
    axes[0].set_ylabel("Subscriptions Started")
    axes[0].legend()

    axes[1].bar(
        monthly_new["start_month"],
        monthly_new["new_mrr_added"],
        color="#388e3c",
        alpha=0.85,
    )
    axes[1].set_title("Monthly Gross New MRR Added ($)", fontweight="bold")
    axes[1].set_ylabel("New MRR Added ($)")
    axes[1].tick_params(axis="x", rotation=45)

    plt.tight_layout()
    fig4_path = os.path.join(FIG_DIR, "day6_monthly_revenue_trends.png")
    plt.savefig(fig4_path, bbox_inches="tight")
    plt.close()

    # ---------------------------------------------------------
    # Generate Quantitative EDA Findings Markdown Report
    # ---------------------------------------------------------
    total_active_mrr = active_paid["mrr_amount"].sum()
    total_active_arr = active_paid["arr_amount"].sum()
    avg_mrr_paid = active_paid["mrr_amount"].mean()
    med_mrr_paid = active_paid["mrr_amount"].median()
    avg_mrr_all_active = active_all["mrr_amount"].mean()

    tier_summary = (
        active_paid.groupby("plan_tier")
        .agg(
            active_paid_subs=("subscription_id", "count"),
            total_seats=("seats", "sum"),
            avg_seats=("seats", "mean"),
            total_mrr=("mrr_amount", "sum"),
            avg_mrr=("mrr_amount", "mean"),
            median_mrr=("mrr_amount", "median"),
            avg_mrr_per_seat=("mrr_per_seat", "mean"),
        )
        .reindex(tier_order)
    )

    billing_summary = (
        active_paid.groupby("billing_frequency")
        .agg(
            active_paid_subs=("subscription_id", "count"),
            total_mrr=("mrr_amount", "sum"),
            avg_mrr=("mrr_amount", "mean"),
        )
    )

    lines = [
        "# Day 6 EDA: Customer, Subscription & Revenue Insights",
        "",
        "Generated automatically by `src/eda_revenue.py` from `accounts_features.csv` and `subscriptions_features.csv`.",
        "",
        "## 1. Headline Revenue & Subscription Metrics (as of 2024-12-31)",
        f"- **Total Accounts:** {len(acc):,} across {acc['industry'].nunique()} industries and {acc['country'].nunique()} countries.",
        f"- **Total Historical Subscriptions:** {len(sub):,} ({len(active_all):,} active, {sub['churn_flag'].sum():,} churned).",
        f"- **Active Paid Subscriptions:** {len(active_paid):,} (excludes {len(active_all) - len(active_paid):,} active `$0` trial subscriptions).",
        f"- **Active MRR (Paid Base):** `${total_active_mrr:,.2f}` | **Active ARR:** `${total_active_arr:,.2f}`.",
        f"- **Average MRR per Active Paid Subscription:** `${avg_mrr_paid:,.2f}` (Median: `${med_mrr_paid:,.2f}`).",
        f"- **Average MRR across All Active Subscriptions (incl. $0 trials):** `${avg_mrr_all_active:,.2f}`.",
        "",
        "## 2. Active Paid Revenue Breakdown by Plan Tier",
        "| Plan Tier | Active Paid Subs | Share of Subs | Total Seats | Avg Seats | Total Active MRR | Share of MRR | Avg MRR | Median MRR | Avg MRR/Seat |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for tier, r in tier_summary.iterrows():
        sub_share = (r["active_paid_subs"] / len(active_paid)) * 100
        mrr_share = (r["total_mrr"] / total_active_mrr) * 100
        lines.append(
            f"| `{tier}` | {int(r['active_paid_subs']):,} | {sub_share:.1f}% | {int(r['total_seats']):,} | "
            f"{r['avg_seats']:.1f} | ${r['total_mrr']:,.2f} | {mrr_share:.1f}% | "
            f"${r['avg_mrr']:,.2f} | ${r['median_mrr']:,.2f} | ${r['avg_mrr_per_seat']:,.2f} |"
        )

    lines.extend([
        "",
        "## 3. Active Paid Revenue Breakdown by Billing Frequency",
        "| Billing Frequency | Active Paid Subs | Share of Subs | Total Active MRR | Share of MRR | Avg MRR |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])

    for freq, r in billing_summary.iterrows():
        sub_share = (r["active_paid_subs"] / len(active_paid)) * 100
        mrr_share = (r["total_mrr"] / total_active_mrr) * 100
        lines.append(
            f"| `{freq}` | {int(r['active_paid_subs']):,} | {sub_share:.1f}% | "
            f"${r['total_mrr']:,.2f} | {mrr_share:.1f}% | ${r['avg_mrr']:,.2f} |"
        )

    lines.extend([
        "",
        "## 4. Plan Change & Guardrail Observations",
        f"- **Plan Change Distribution (All 5,000 Subscriptions):** `{sub['plan_change_type'].value_counts().to_dict()}`.",
        "- **Trial Isolation:** Zero-dollar trial subscriptions (`is_trial=True`) account for 778 total subscriptions and must be filtered or segmented when computing ARPU/average revenue per paid subscription.",
        "- **Visual Outputs Saved:**",
        "  - `reports/figures/day6_account_mix.png`",
        "  - `reports/figures/day6_plan_billing_mix.png`",
        "  - `reports/figures/day6_mrr_seat_distributions.png`",
        "  - `reports/figures/day6_monthly_revenue_trends.png`",
    ])

    with open(INSIGHTS_DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("Day 6 Revenue & Subscription EDA complete! Charts saved to reports/figures/ and insights written to docs/eda_revenue_insights.md.")


if __name__ == "__main__":
    main()