# 📊 Egypt Retail Executive BI Dashboard (BIDM – Assignment 3)

An interactive Business Intelligence & OLAP decision-support web application built with **Python, Streamlit, and Plotly** and deployed continuously via **GitHub & Streamlit Community Cloud**.

🔗 **Live Dashboard URL:** `https://your-username-bidm-bi-dashboard.streamlit.app` *(Update after Step 3 deployment)*

---

## 🧊 Key BI & OLAP Capabilities
* **Real-Time OLAP Slice & Dice:** Multi-dimensional sidebar filtering across Fiscal Year, Branch, Product Category, and Sales Channel with empty-state protection.
* **HOLAP Performance Pattern:** Uses `@st.cache_data` for sub-5ms summary KPI rendering while preserving granular row-level drill-down and CSV export.
* **4 Interactive Plotly Visuals:**
  1. **Ranked Horizontal Bar Chart:** Category revenue scale color-encoded by profit margin %.
  2. **Dual-Axis Executive Combo Chart:** Monthly revenue bars paired with net profit margin % trendlines.
  3. **4D Marketing ROAS Bubble Scatter:** Marketing spend vs. revenue with profit bubble sizing and OLS linear regression.
  4. **Interactive Sunburst Drill-Down:** Hierarchical exploration (`Branch → Category → Channel`).
* **Executive Scorecard:** Inline progress bars, CSAT scores, and monthly sparkline trend arrays.

---

## 💡 Top 3 Actionable Business Recommendations
1. **Audit Giza Electronics Operations (Q1 Margin & CSAT Alert):** Giza Electronics experienced margin compression (~14.8%) and lower customer satisfaction (< 3.85/5.0) during Q1 2026. Conduct an immediate supplier pricing, discount-cap, and warranty fulfillment review for Giza.
2. **Scale High-Margin Categories (Beauty & Fashion):** While Electronics leads top-line revenue, **Beauty & Care (~42% margin)** and **Fashion (~36% margin)** generate superior return on ad spend (ROAS). Reallocate Q3/Q4 digital ad budget toward these high-margin lines.
3. **Pre-Stock Alexandria Ahead of Summer & Expand New Capital Digital:** Alexandria revenue surges ~22% during June–August coastal peak demand, while New Capital leads YoY growth (+29%) with 52%+ online orders—prioritize inventory allocation and mobile checkout optimization in both markets.

---

## 🚀 Run Locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # On macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python data/generate_data.py
streamlit run app.py