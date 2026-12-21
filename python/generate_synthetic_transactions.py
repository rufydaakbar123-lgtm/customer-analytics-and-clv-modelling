"""
Generate a reproducible synthetic retail transaction dataset for RFM,
segmentation, cohort retention, purchase behaviour, and CLV demonstrations.
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 7
N_CUSTOMERS = 1500
START_DATE = pd.Timestamp("2025-01-01")
END_DATE = pd.Timestamp("2025-12-31")
CATEGORIES = ["Apparel", "Electronics", "Home & Kitchen", "Beauty", "Groceries"]


def generate_transactions(n_customers: int = N_CUSTOMERS, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    total_days = (END_DATE - START_DATE).days

    rows = []
    order_seq = 1
    for cid in range(1, n_customers + 1):
        customer_id = f"CUST-{cid:05d}"
        first_offset = int(rng.integers(0, int(total_days * 0.75)))
        n_orders = int(np.clip(rng.poisson(4.2) + 1, 1, 18))
        preferred_cat = rng.choice(CATEGORIES)
        base_spend = float(rng.lognormal(mean=4.1, sigma=0.55))

        dates = sorted(
            START_DATE + pd.Timedelta(days=int(d))
            for d in rng.integers(first_offset, total_days + 1, size=n_orders)
        )
        for d in dates:
            cat = preferred_cat if rng.random() < 0.55 else rng.choice(CATEGORIES)
            value = round(max(12.0, base_spend * rng.uniform(0.6, 1.5)), 2)
            rows.append({
                "order_id": f"ORD-{order_seq:07d}",
                "customer_id": customer_id,
                "order_date": d.strftime("%Y-%m-%d"),
                "category": cat,
                "order_value": value,
                "order_status": "COMPLETED",
            })
            order_seq += 1

    return pd.DataFrame(rows)


def main() -> None:
    out_dir = Path("data/raw")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "synthetic_retail_transactions.csv"
    df = generate_transactions()
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df):,} synthetic orders for {df['customer_id'].nunique():,} customers at {out_path}")


if __name__ == "__main__":
    main()
