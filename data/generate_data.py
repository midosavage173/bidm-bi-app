from pathlib import Path
import numpy as np
import pandas as pd

def create_dataset():
    np.random.seed(42)
    dates = pd.date_range("2025-01-01", "2026-06-30", freq="D")
    branches = ["Cairo", "Alexandria", "Giza", "New Capital", "Mansoura"]
    categories = ["Electronics", "Home Appliances", "Groceries", "Fashion", "Beauty & Care"]
    channels = ["Online", "In-Store"]

    branch_weights = {"Cairo": 1.45, "Alexandria": 1.12, "Giza": 0.98, "New Capital": 0.92, "Mansoura": 0.72}
    cat_base_rev = {"Electronics": 48000, "Home Appliances": 38000, "Groceries": 31000, "Fashion": 24000, "Beauty & Care": 19500}
    cat_margin = {"Electronics": 0.195, "Home Appliances": 0.232, "Groceries": 0.135, "Fashion": 0.362, "Beauty & Care": 0.420}

    rows = []
    for dt in dates:
        for branch in branches:
            # 2-3 category entries per branch per day for realistic volume
            sampled_cats = np.random.choice(categories, size=3, replace=False)
            for cat in sampled_cats:
                channel = np.random.choice(channels, p=[0.52, 0.48] if branch in ["Cairo", "New Capital"] else [0.38, 0.62])
                
                # Base revenue with YoY growth and seasonality
                yoy_mult = 1.15 if dt.year == 2026 else 1.0
                if branch == "New Capital" and dt.year == 2026:
                    yoy_mult = 1.29
                seasonal = 1.22 if (branch == "Alexandria" and dt.month in [6, 7, 8]) else (0.86 if dt.month == 3 else 1.0)
                
                rev = cat_base_rev[cat] * branch_weights[branch] * yoy_mult * seasonal * np.random.uniform(0.82, 1.18)
                margin = cat_margin[cat] * np.random.uniform(0.92, 1.08)
                rating = np.random.uniform(4.15, 4.85)

                # Simulate Giza Q1 2026 Electronics margin & CSAT anomaly
                if branch == "Giza" and cat == "Electronics" and dt.year == 2026 and dt.month in [1, 2, 3]:
                    margin = np.random.uniform(0.135, 0.162)
                    rating = np.random.uniform(3.40, 3.85)

                profit = rev * margin
                mkt_spend = rev * np.random.uniform(0.08, 0.14)
                orders = max(5, int(rev / np.random.uniform(850, 2200)))

                rows.append({
                    "Date": dt.strftime("%Y-%m-%d"),
                    "Year": dt.year,
                    "Quarter": f"{dt.year}-Q{(dt.month - 1)//3 + 1}",
                    "YearMonth": dt.strftime("%Y-%m"),
                    "Branch": branch,
                    "Category": cat,
                    "Channel": channel,
                    "Orders": orders,
                    "Revenue_EGP": round(rev, 2),
                    "Profit_EGP": round(profit, 2),
                    "Marketing_Spend_EGP": round(mkt_spend, 2),
                    "Customer_Rating": round(rating, 2),
                })

    df = pd.DataFrame(rows)
    out_path = Path(__file__).parent / "egypt_retail_sales.csv"
    df.to_csv(out_path, index=False)
    print(f"Saved {len(df):,} rows to {out_path}")

if __name__ == "__main__":
    create_dataset()