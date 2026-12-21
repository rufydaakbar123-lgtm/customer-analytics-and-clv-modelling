"""
Customer Analytics & CLV Modelling Pipeline (Python / Pandas).

Produces:
- RFM metrics, quintile scores, and customer segments
- Estimated 12-month & lifetime CLV per customer (margin-adjusted)
- Monthly acquisition cohort retention matrix
- Purchase behaviour summary by category
- Segment summary & visualization chart
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

GROSS_MARGIN = 0.28
DISCOUNT_RATE = 0.10


def assign_segment(row: pd.Series) -> str:
    r, f, m = row["r_score"], row["f_score"], row["m_score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 4:
        return "Loyal Customers"
    if r >= 4 and f in (2, 3):
        return "Potential Loyalists"
    if r >= 4 and f == 1:
        return "New Customers"
    if r == 3 and f <= 2:
        return "Need Attention"
    if r == 2 and f >= 3:
        return "At Risk"
    if r == 1 and f >= 4:
        return "Cannot Lose Them"
    return "Hibernating"


def compute_rfm_and_clv(df: pd.DataFrame) -> pd.DataFrame:
    snapshot_date = df["order_date"].max() + pd.Timedelta(days=1)
    rfm = (
        df.groupby("customer_id", as_index=False)
        .agg(
            last_order_date=("order_date", "max"),
            first_order_date=("order_date", "min"),
            frequency=("order_id", "nunique"),
            monetary_value=("order_value", "sum"),
            avg_order_value=("order_value", "mean"),
        )
    )
    rfm["recency_days"] = (snapshot_date - rfm["last_order_date"]).dt.days
    rfm["tenure_days"] = ((snapshot_date - rfm["first_order_date"]).dt.days).clip(lower=1)

    rfm["r_score"] = pd.qcut(rfm["recency_days"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary_value"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["rfm_code"] = (
        rfm["r_score"].astype(str) + rfm["f_score"].astype(str) + rfm["m_score"].astype(str)
    )
    rfm["customer_segment"] = rfm.apply(assign_segment, axis=1)

    # Repeat purchase & retention proxy
    repeat_rate = (rfm["frequency"] > 1).mean()
    churn_rate = max(0.05, 1.0 - repeat_rate)
    annualized_freq = rfm["frequency"] * (365.0 / rfm["tenure_days"].clip(lower=90))

    rfm["annualized_margin"] = (rfm["avg_order_value"] * annualized_freq * GROSS_MARGIN).round(2)
    rfm["projected_clv"] = (
        rfm["annualized_margin"] / (churn_rate + DISCOUNT_RATE)
    ).round(2)
    return rfm.sort_values("projected_clv", ascending=False)


def compute_cohort_retention(df: pd.DataFrame) -> pd.DataFrame:
    work = df.copy()
    work["order_month"] = work["order_date"].dt.to_period("M")
    first_month = work.groupby("customer_id")["order_month"].transform("min")
    work["cohort_month"] = first_month
    work["cohort_index"] = (
        (work["order_month"].dt.year - work["cohort_month"].dt.year) * 12
        + (work["order_month"].dt.month - work["cohort_month"].dt.month)
    )
    cohort_counts = work.pivot_table(
        index="cohort_month",
        columns="cohort_index",
        values="customer_id",
        aggfunc="nunique",
    )
    cohort_sizes = cohort_counts.iloc[:, 0]
    retention = cohort_counts.divide(cohort_sizes, axis=0) * 100.0
    return retention.round(2)


def compute_purchase_behaviour(df: pd.DataFrame) -> pd.DataFrame:
    work = df.sort_values(["customer_id", "order_date"]).copy()
    work["days_since_prev"] = work.groupby("customer_id")["order_date"].diff().dt.days
    summary = (
        work.groupby("category", as_index=False)
        .agg(
            unique_buyers=("customer_id", "nunique"),
            total_orders=("order_id", "nunique"),
            total_revenue=("order_value", "sum"),
            avg_order_value=("order_value", "mean"),
            avg_days_between_orders=("days_since_prev", "mean"),
        )
    )
    return summary.sort_values("total_revenue", ascending=False).round(2)


def plot_segment_revenue(rfm: pd.DataFrame, out_path: Path) -> None:
    seg = (
        rfm.groupby("customer_segment", as_index=False)
        .agg(customers=("customer_id", "nunique"), revenue=("monetary_value", "sum"))
        .sort_values("revenue", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(seg["customer_segment"], seg["revenue"], color="#00A8E8")
    ax.set_title("Revenue Contribution by RFM Customer Segment", fontsize=13, fontweight="bold")
    ax.set_xlabel("Total Revenue (Synthetic Demo Currency)")
    for idx, row in enumerate(seg.itertuples()):
        ax.text(row.revenue, idx, f"  {row.customers:,} cust", va="center", fontsize=8.5)
    plt.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    raw_path = Path("data/raw/synthetic_retail_transactions.csv")
    if not raw_path.exists():
        raise FileNotFoundError(
            f"{raw_path} not found. Run `python python/generate_synthetic_transactions.py` first."
        )

    out_dir = Path("data/processed")
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(raw_path, parse_dates=["order_date"])
    rfm = compute_rfm_and_clv(df)
    retention = compute_cohort_retention(df)
    behaviour = compute_purchase_behaviour(df)

    rfm.to_csv(out_dir / "rfm_clv_customers.csv", index=False)
    retention.to_csv(out_dir / "cohort_retention_pct.csv")
    behaviour.to_csv(out_dir / "purchase_behaviour_by_category.csv", index=False)
    plot_segment_revenue(rfm, out_dir / "segment_revenue.png")

    print("Saved Customer Analytics & CLV outputs to:", out_dir.resolve())
    print("\n--- Segment Summary ---")
    print(
        rfm.groupby("customer_segment")
        .agg(customers=("customer_id", "count"), avg_clv=("projected_clv", "mean"))
        .round(2)
        .sort_values("avg_clv", ascending=False)
    )


if __name__ == "__main__":
    main()
