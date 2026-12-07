from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ------------------------------------------------------------------
# 1. Page Configuration
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Egypt Retail Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# 2. Cached Data Loading (Cloud-Safe Relative Path)
# ------------------------------------------------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    csv_path = Path(__file__).parent / "data" / "egypt_retail_sales.csv"
    df = pd.read_csv(csv_path)
    df["Date"] = pd.to_datetime(df["Date"])
    df["Profit_Margin_Pct"] = (df["Profit_EGP"] / df["Revenue_EGP"]) * 100
    return df

df = load_data()

# ------------------------------------------------------------------
# 3. Sidebar OLAP Slice & Dice Controls
# ------------------------------------------------------------------
st.sidebar.title("🧊 OLAP Slice & Dice")
st.sidebar.caption("Filter across dimensions in real time")

years = sorted(df["Year"].unique().tolist())
selected_years = st.sidebar.multiselect("1. Fiscal Year", options=years, default=years)

branches = sorted(df["Branch"].unique().tolist())
selected_branches = st.sidebar.multiselect("2. Branch Location", options=branches, default=branches)

categories = sorted(df["Category"].unique().tolist())
selected_categories = st.sidebar.multiselect("3. Product Category", options=categories, default=categories)

channels = sorted(df["Channel"].unique().tolist())
selected_channels = st.sidebar.multiselect("4. Sales Channel", options=channels, default=channels)

# Apply multi-dimensional OLAP Dice filter
filtered = df[
    df["Year"].isin(selected_years)
    & df["Branch"].isin(selected_branches)
    & df["Category"].isin(selected_categories)
    & df["Channel"].isin(selected_channels)
]

# Guard against empty filter selections
if filtered.empty:
    st.warning("⚠️ No transactions match your current filter combination. Please select at least one option per filter.")
    st.stop()

# ------------------------------------------------------------------
# 4. Header & Executive KPI Cards with Context Deltas
# ------------------------------------------------------------------
st.title("📊 Egypt Retail Executive BI Dashboard")
st.markdown("Interactive OLAP decision-support cockpit tracking revenue scale, profitability, marketing ROAS, and branch CSAT.")

total_rev = filtered["Revenue_EGP"].sum()
total_prof = filtered["Profit_EGP"].sum()
avg_margin = (total_prof / total_rev) * 100 if total_rev > 0 else 0.0
avg_rating = filtered["Customer_Rating"].mean()
blended_roas = total_rev / filtered["Marketing_Spend_EGP"].sum()

# Calculate YoY comparison if both 2025 and 2026 are present
rev_2026 = filtered[filtered["Year"] == 2026]["Revenue_EGP"].sum()
rev_2025_h1 = filtered[(filtered["Year"] == 2025) & (filtered["Date"].dt.month <= 6)]["Revenue_EGP"].sum()
yoy_delta = f"{((rev_2026 - rev_2025_h1) / rev_2025_h1 * 100):+.1f}% H1 YoY" if (rev_2026 > 0 and rev_2025_h1 > 0) else "Filtered Period"

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Revenue", f"EGP {total_rev / 1e6:,.2f}M", yoy_delta)
k2.metric("Net Profit", f"EGP {total_prof / 1e6:,.2f}M", f"ROAS: {blended_roas:.1f}x")
k3.metric("Profit Margin", f"{avg_margin:.1f}%", f"{avg_margin - 24.0:+.1f} pts vs 24% Target")
k4.metric("Avg Customer Rating", f"{avg_rating:.2f} / 5.0", "Target ≥ 4.20")

# ------------------------------------------------------------------
# 5. Automated Insight & Alert Engine
# ------------------------------------------------------------------
branch_perf = filtered.groupby("Branch", as_index=False).agg(
    Revenue=("Revenue_EGP", "sum"),
    Profit=("Profit_EGP", "sum"),
    Rating=("Customer_Rating", "mean"),
)
branch_perf["Margin"] = (branch_perf["Profit"] / branch_perf["Revenue"]) * 100

top_branch = branch_perf.sort_values("Revenue", ascending=False).iloc[0]
lowest_csat_row = branch_perf.sort_values("Rating", ascending=True).iloc[0]

col_alert1, col_alert2 = st.columns(2)
with col_alert1:
    share_pct = (top_branch["Revenue"] / total_rev) * 100
    st.success(
        f"🏆 **Top Performer:** **{top_branch['Branch']}** leads with **EGP {top_branch['Revenue']/1e6:.2f}M** "
        f"({share_pct:.1f}% share) at a **{top_branch['Margin']:.1f}%** profit margin."
    )
with col_alert2:
    if lowest_csat_row["Rating"] < 4.10 or lowest_csat_row["Margin"] < 24.0:
        st.warning(
            f"⚠️ **Action Needed:** **{lowest_csat_row['Branch']}** shows **⭐ {lowest_csat_row['Rating']:.2f}** CSAT "
            f"and **{lowest_csat_row['Margin']:.1f}%** margin. Drill down into Q1 category operations."
        )
    else:
        st.info("✅ **Operational Health:** All selected branches meet both the 24.0% margin and 4.10 CSAT benchmarks.")

st.divider()

# ------------------------------------------------------------------
# 6. Multi-Tab Analytical Views
# ------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📈 Executive Visuals", "🏆 Branch Scorecard", "🔎 OLAP Drill-Down & Export"])

with tab1:
    c1, c2 = st.columns(2)

    # Chart 1: Ranked Horizontal Bar (Color-Encoded Margin %)
    with c1:
        st.subheader("1. Category Revenue vs. Margin %")
        cat_df = filtered.groupby("Category", as_index=False).agg(
            Revenue=("Revenue_EGP", "sum"),
            Profit=("Profit_EGP", "sum"),
        ).sort_values("Revenue", ascending=True)
        cat_df["Margin"] = (cat_df["Profit"] / cat_df["Revenue"]) * 100

        fig_bar = px.bar(
            cat_df,
            x="Revenue",
            y="Category",
            orientation="h",
            color="Margin",
            color_continuous_scale="Tealgrn",
            text_auto=".3s",
            template="plotly_dark",
            labels={"Revenue": "Revenue (EGP)", "Margin": "Margin %"},
        )
        fig_bar.update_layout(height=380, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_bar, width="stretch")

    # Chart 2: Dual-Axis Monthly Trend (Bars = Revenue, Line = Margin %)
    with c2:
        st.subheader("2. Monthly Revenue & Margin Trend")
        monthly = filtered.groupby("YearMonth", as_index=False).agg(
            Revenue=("Revenue_EGP", "sum"),
            Profit=("Profit_EGP", "sum"),
        ).sort_values("YearMonth")
        monthly["Margin_Pct"] = (monthly["Profit"] / monthly["Revenue"]) * 100

        fig_dual = make_subplots(specs=[[{"secondary_y": True}]])
        fig_dual.add_trace(
            go.Bar(x=monthly["YearMonth"], y=monthly["Revenue"], name="Revenue (EGP)", marker_color="#3B82F6", opacity=0.85),
            secondary_y=False,
        )
        fig_dual.add_trace(
            go.Scatter(
                x=monthly["YearMonth"],
                y=monthly["Margin_Pct"],
                name="Margin %",
                mode="lines+markers",
                line=dict(color="#10B981", width=3),
            ),
            secondary_y=True,
        )
        fig_dual.update_layout(
            height=380,
            hovermode="x unified",
            template="plotly_dark",
            margin=dict(l=10, r=10, t=20, b=10),
            legend=dict(orientation="h", y=1.12),
        )
        fig_dual.update_yaxes(title_text="Revenue (EGP)", secondary_y=False)
        fig_dual.update_yaxes(title_text="Profit Margin (%)", secondary_y=True)
        st.plotly_chart(fig_dual, width="stretch")

    c3, c4 = st.columns(2)

    # Chart 3: 4-Dimensional Bubble Scatter + OLS Trendline
    with c3:
        st.subheader("3. Marketing Spend vs. Revenue (ROAS)")
        agg_scatter = filtered.groupby(["Branch", "Category"], as_index=False).agg(
            Marketing_Spend_EGP=("Marketing_Spend_EGP", "sum"),
            Revenue_EGP=("Revenue_EGP", "sum"),
            Profit_EGP=("Profit_EGP", "sum"),
        )
        fig_scatter = px.scatter(
            agg_scatter,
            x="Marketing_Spend_EGP",
            y="Revenue_EGP",
            size="Profit_EGP",
            color="Category",
            hover_name="Branch",
            trendline="ols",
            template="plotly_dark",
            labels={"Marketing_Spend_EGP": "Marketing Spend (EGP)", "Revenue_EGP": "Revenue (EGP)"},
        )
        fig_scatter.update_layout(height=400, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_scatter, width="stretch")

    # Chart 4: Interactive Hierarchy Drilldown (Sunburst)
    with c4:
        st.subheader("4. Hierarchical Revenue Drill-Down")
        fig_sun = px.sunburst(
            filtered,
            path=["Branch", "Category", "Channel"],
            values="Revenue_EGP",
            color="Profit_Margin_Pct",
            color_continuous_scale="Blues",
            template="plotly_dark",
        )
        fig_sun.update_layout(height=400, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_sun, width="stretch")

with tab2:
    st.subheader("Executive Branch Scorecard & Trend Sparklines")
    monthly_series = (
        filtered.groupby(["Branch", "YearMonth"], as_index=False)["Revenue_EGP"]
        .sum()
        .sort_values("YearMonth")
        .groupby("Branch")["Revenue_EGP"]
        .apply(list)
        .reset_index(name="Monthly_Trend")
    )

    scorecard = branch_perf.merge(monthly_series, on="Branch").sort_values("Revenue", ascending=False)
    scorecard["Revenue_M"] = scorecard["Revenue"] / 1e6
    max_rev_m = max(1.0, float(scorecard["Revenue_M"].max()))

    st.dataframe(
        scorecard[["Branch", "Revenue_M", "Margin", "Rating", "Monthly_Trend"]],
        width="stretch",
        hide_index=True,
        column_config={
            "Branch": st.column_config.TextColumn("Branch"),
            "Revenue_M": st.column_config.ProgressColumn(
                "Revenue (EGP)", format="EGP %.2fM", min_value=0, max_value=max_rev_m
            ),
            "Margin": st.column_config.NumberColumn("Profit Margin", format="%.1f%%"),
            "Rating": st.column_config.NumberColumn("CSAT Score", format="⭐ %.2f"),
            "Monthly_Trend": st.column_config.LineChartColumn("Monthly Revenue Trend"),
        },
    )

with tab3:
    st.subheader("Granular Transaction Explorer & CSV Export")
    st.dataframe(
        filtered.sort_values("Date", ascending=False).head(250),
        width="stretch",
        hide_index=True,
    )
    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Slice as CSV",
        data=csv_bytes,
        file_name="filtered_egypt_retail_bi.csv",
        mime="text/csv",
    )
