import os
import pandas as pd
import numpy as np

RAW_DIR = "data/raw"
OUTPUT_DOC = "docs/data_quality_log.md"

FILES = {
    "accounts": "ravenstack_accounts.csv",
    "subscriptions": "ravenstack_subscriptions.csv",
    "feature_usage": "ravenstack_feature_usage.csv",
    "support_tickets": "ravenstack_support_tickets.csv",
    "churn_events": "ravenstack_churn_events.csv",
}


def profile_dataframe(name: str, df: pd.DataFrame) -> str:
    lines = []
    lines.append(f"## Table: `{name}`")
    lines.append(f"- **Shape:** {df.shape[0]:,} rows x {df.shape[1]} columns")
    lines.append(f"- **Exact Duplicate Rows:** {df.duplicated().sum():,}")
    lines.append("")

    # 1. Column Schema, Nulls & Cardinality
    lines.append("### 1. Column Overview (Types, Nulls & Cardinality)")
    lines.append("| Column | Dtype | Non-Null | Null Count | Null % | Unique Values | Sample Values |")
    lines.append("| :--- | :--- | :---: | :---: | :---: | :---: | :--- |")

    for col in df.columns:
        dtype = str(df[col].dtype)
        non_null = df[col].notnull().sum()
        null_cnt = df[col].isnull().sum()
        null_pct = (null_cnt / len(df)) * 100 if len(df) > 0 else 0.0
        n_unique = df[col].nunique(dropna=True)
        samples = df[col].dropna().unique()[:3]
        sample_str = ", ".join([str(s) for s in samples])
        lines.append(
            f"| `{col}` | `{dtype}` | {non_null:,} | {null_cnt:,} | {null_pct:.2f}% | {n_unique:,} | `{sample_str}` |"
        )
    lines.append("")

    # 2. Numeric Descriptive Statistics
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if num_cols:
        lines.append("### 2. Numeric Ranges & Descriptive Statistics")
        lines.append("| Column | Count | Mean | Std | Min | 25% | 50% (Median) | 75% | Max |")
        lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
        desc = df[num_cols].describe().T
        for col, row in desc.iterrows():
            lines.append(
                f"| `{col}` | {int(row['count']):,} | {row['mean']:,.2f} | {row['std']:,.2f} | "
                f"{row['min']:,.2f} | {row['25%']:,.2f} | {row['50%']:,.2f} | {row['75%']:,.2f} | {row['max']:,.2f} |"
            )
        lines.append("")

    # 3. Object / Categorical / Date Ranges
    cat_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
    if cat_cols:
        lines.append("### 3. Categorical & Date Column Summary")
        lines.append("| Column | Unique Count | Top Value | Top Freq | Min (Lexical/Date) | Max (Lexical/Date) |")
        lines.append("| :--- | :---: | :--- | :---: | :--- | :--- |")
        for col in cat_cols:
            non_null_series = df[col].dropna().astype(str)
            n_uniq = non_null_series.nunique()
            if len(non_null_series) > 0:
                top_val = non_null_series.mode().iloc[0]
                top_freq = (non_null_series == top_val).sum()
                min_val = non_null_series.min()
                max_val = non_null_series.max()
            else:
                top_val, top_freq, min_val, max_val = "N/A", 0, "N/A", "N/A"
            lines.append(
                f"| `{col}` | {n_uniq:,} | `{top_val}` | {top_freq:,} | `{min_val}` | `{max_val}` |"
            )
        lines.append("")

    lines.append("---")
    lines.append("")
    return "\n".join(lines)


def main():
    os.makedirs("docs", exist_ok=True)
    report_lines = [
        "# RavenStack Dataset Profiling & Initial Data Quality Log",
        "",
        "Generated automatically by `src/profile_data.py` on **Day 2** of the execution schedule.",
        "",
        "## Executive Row Count Check",
        "| Table | CSV File | Actual Rows | Expected Rows | Status |",
        "| :--- | :--- | :---: | :---: | :---: |",
    ]

    expected_counts = {
        "accounts": 500,
        "subscriptions": 5000,
        "feature_usage": 25000,
        "support_tickets": 2000,
        "churn_events": 600,
    }

    dataframes = {}
    total_rows = 0

    for table_name, filename in FILES.items():
        filepath = os.path.join(RAW_DIR, filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Missing expected raw file: {filepath}")
        df = pd.read_csv(filepath)
        dataframes[table_name] = df
        actual = len(df)
        total_rows += actual
        expected = expected_counts[table_name]
        status = "MATCH" if actual == expected else f"DIFF ({actual - expected:+d})"
        report_lines.append(
            f"| `{table_name}` | `{filename}` | {actual:,} | {expected:,} | {status} |"
        )

    report_lines.append(f"| **Total** | **All 5 tables** | **{total_rows:,}** | **33,100** | **{'MATCH' if total_rows == 33100 else 'CHECK'}** |")
    report_lines.append("")
    report_lines.append("---")
    report_lines.append("")

    for table_name, df in dataframes.items():
        report_lines.append(profile_dataframe(table_name, df))

    with open(OUTPUT_DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    print(f"Profiling complete! Report saved to {OUTPUT_DOC} (Total records profiled: {total_rows:,}).")


if __name__ == "__main__":
    main()