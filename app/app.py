

import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl Dashboard", layout="wide")


st.markdown("""
<style>
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] label p,
    section[data-testid="stSidebar"] label div,
    section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
    section[data-testid="stSidebar"] [data-testid="stRadio"] label span,
    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] p,
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    section[data-testid="stSidebar"] small {
        color: #F8FAFC !important;
    }
    section[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
        background-color: #1E293B !important;
        border-color: #475569 !important;
    }
</style>
""", unsafe_allow_html=True)



st.markdown("""
<style>
    /* Ensure both sidebar container and inner content get dark navy background */
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important;
        border-right: 1px solid #334155 !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: #F1F5F9 !important;
    }
    section[data-testid="stSidebar"] .stCaption {
        color: #94A3B8 !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #1E293B !important;
        border-color: #475569 !important;
        color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] span[data-baseweb="tag"] {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        border-radius: 6px !important;
    }
</style>
""", unsafe_allow_html=True)



st.markdown("""
<style>
    /* Midnight-Navy Executive Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important;
        border-right: 1px solid #334155 !important;
        border-top: none !important;
    }
    [data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"],
    [data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] {
        background-color: #1E293B !important;
        border-color: #475569 !important;
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] span[data-baseweb="tag"] {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        border-radius: 6px !important;
    }

    /* Executive Experiment Summary Card */
    .exp-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 20px 24px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        margin-top: 10px;
        margin-bottom: 18px;
    }
    .exp-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 12px;
    }
    .exp-title {
        font-size: 20px;
        font-weight: 700;
        color: #0F172A;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .exp-badge {
        font-size: 11px;
        font-weight: 700;
        background: #EFF6FF;
        color: #2563EB;
        border: 1px solid #BFDBFE;
        padding: 3px 9px;
        border-radius: 999px;
        letter-spacing: 0.03em;
    }
    .kpi-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 16px;
    }
    .pill {
        font-size: 12px;
        font-weight: 600;
        padding: 5px 12px;
        border-radius: 8px;
        border: 1px solid transparent;
    }
    .pill-neutral { background: #F8FAFC; color: #334155; border-color: #E2E8F0; }
    .pill-green   { background: #ECFDF5; color: #047857; border-color: #A7F3D0; }
    .pill-red     { background: #FEF2F2; color: #B91C1C; border-color: #FECACA; }

    /* Styled Experiment Table */
    .exp-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;
        font-family: Inter, -apple-system, sans-serif;
    }
    .exp-table thead th {
        text-align: left;
        padding: 10px 10px;
        background: #F8FAFC;
        color: #475569;
        font-weight: 600;
        border-bottom: 1px solid #E2E8F0;
        white-space: nowrap;
    }
    .exp-table thead th.num, .exp-table tbody td.num {
        text-align: right;
        font-variant-numeric: tabular-nums;
    }
    .exp-table tbody td {
        padding: 11px 10px;
        border-bottom: 1px solid #F1F5F9;
        color: #0F172A;
        vertical-align: middle;
    }
    .exp-table tbody tr:last-child td { border-bottom: none; }
    .exp-table tbody tr:hover { background: #F8FAFC; }
    .txt-green { color: #059669; font-weight: 600; }
    .txt-red   { color: #DC2626; font-weight: 600; }
    .status-pill {
        display: inline-block;
        font-size: 11px;
        font-weight: 600;
        padding: 3px 8px;
        border-radius: 6px;
        white-space: nowrap;
    }
    .st-muted { background: #F1F5F9; color: #64748B; border: 1px solid #E2E8F0; }
    .st-green { background: #ECFDF5; color: #047857; border: 1px solid #A7F3D0; }
    .st-red   { background: #FEF2F2; color: #B91C1C; border: 1px solid #FECACA; }
</style>
""", unsafe_allow_html=True)



def kpi_card(label, value, href, accent, bg_top, delta_text=None):
    delta_html = (
        f'<div style="margin-top:8px;display:inline-block;padding:3px 8px;border-radius:999px;'
        f'background:#F1F5F9;color:#475569;font-size:11px;font-weight:600;white-space:nowrap;">{delta_text}</div>'
        if delta_text else ''
    )
    return (
        f'<a href="{href}" target="_blank" style="text-decoration:none;display:block;color:inherit;">'
        f'<div class="clickable-kpi" style="border-top:4px solid {accent};'
        f'background:linear-gradient(180deg,{bg_top} 0%,#FFFFFF 65%);'
        f'border-left:1px solid #E2E8F0;border-right:1px solid #E2E8F0;border-bottom:1px solid #E2E8F0;'
        f'border-radius:10px;padding:14px 16px;min-height:112px;'
        f'box-shadow:0 1px 2px rgba(15,23,42,0.04);transition:all 0.2s ease;cursor:pointer;">'
        f'<div style="font-size:11px;font-weight:600;color:#64748B;text-transform:uppercase;letter-spacing:0.03em;">{label}</div>'
        f'<div style="font-size:25px;font-weight:700;color:#0F172A;margin-top:4px;line-height:1.15;">{value}</div>'
        f'{delta_html}'
        f'</div></a>'
    )


st.markdown("""
<style>
    .clickable-kpi:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 18px rgba(37, 99, 235, 0.14) !important;
    }
</style>
""", unsafe_allow_html=True)



st.markdown("""
<style>
    /* Soft gradient page background */
    .stApp {
        background: linear-gradient(135deg, #F8FAFC 0%, #EEF2FF 50%, #F0FDF4 100%);
    }
    /* Tinted sidebar with indigo top accent bar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #EEF2FF 0%, #F8FAFC 40%, #F0F9FF 100%) !important;
        border-right: 1px solid #CBD5E1;
        border-top: 4px solid #2563EB;
    }
    /* Colorful gradient title text */
    h1 {
        background: linear-gradient(90deg, #1E3A8A, #2563EB, #0D9488);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
    }
    /* Distinct top accent stripes on all 6 KPI cards */
    div[data-testid="stHorizontalBlock"] > div:nth-child(1) [data-testid="stMetric"] {
        border-top: 4px solid #2563EB !important;
        background: linear-gradient(180deg, #EFF6FF 0%, #FFFFFF 65%);
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) [data-testid="stMetric"] {
        border-top: 4px solid #7C3AED !important;
        background: linear-gradient(180deg, #F5F3FF 0%, #FFFFFF 65%);
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(3) [data-testid="stMetric"] {
        border-top: 4px solid #0891B2 !important;
        background: linear-gradient(180deg, #ECFEFF 0%, #FFFFFF 65%);
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(4) [data-testid="stMetric"] {
        border-top: 4px solid #EF4444 !important;
        background: linear-gradient(180deg, #FEF2F2 0%, #FFFFFF 65%);
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(5) [data-testid="stMetric"] {
        border-top: 4px solid #10B981 !important;
        background: linear-gradient(180deg, #ECFDF5 0%, #FFFFFF 65%);
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(6) [data-testid="stMetric"] {
        border-top: 4px solid #F59E0B !important;
        background: linear-gradient(180deg, #FFFBEB 0%, #FFFFFF 65%);
    }
    /* Vibrant hover effect on KPI cards & View Data buttons */
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        transition: all 0.2s ease;
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.12) !important;
    }
    button[data-testid="stPopoverButton"] {
        background: #FFFFFF !important;
        border: 1px solid #BFDBFE !important;
        color: #1D4ED8 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 12px !important;
    }
    button[data-testid="stPopoverButton"]:hover {
        background: #2563EB !important;
        color: #FFFFFF !important;
    }
    /* Soft colorful active tab pill */
    button[data-baseweb="tab"][aria-selected="true"] {
        background: #DBEAFE !important;
        color: #1E40AF !important;
        border-radius: 8px 8px 0 0 !important;
        padding: 6px 14px !important;
        font-weight: 700 !important;
    }
    /* Richer CFO Verdict banner */
    div[data-testid="stAlert"] {
        background: linear-gradient(90deg, #EFF6FF 0%, #F0FDF4 100%) !important;
        border-left: 5px solid #2563EB !important;
    }
</style>
""", unsafe_allow_html=True)


st.markdown("""
<style>
    /* Hide Streamlit header anchor link icons */
    h1 a, h2 a, h3 a { display: none !important; }
    /* Tighten top title spacing */
    .block-container { padding-top: 2rem; }
    /* Card-style KPI tiles */
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 14px 16px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    [data-testid="stMetricLabel"] p {
        font-size: 12px !important;
        font-weight: 600 !important;
        color: #64748B !important;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    [data-testid="stMetricValue"] {
        font-size: 26px !important;
        font-weight: 700 !important;
        color: #0F172A !important;
    }
    /* Prevent delta truncation on Margin / Order */
    [data-testid="stMetricDelta"] {
        font-size: 11px !important;
        white-space: normal !important;
        line-height: 1.25 !important;
    }
    /* Accent bar on CFO Verdict alert */
    div[data-testid="stAlert"] {
        border-left: 4px solid #2563EB !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
</style>
""", unsafe_allow_html=True)


LAUNCH = pd.Timestamp("2026-09-28 00:00:00")

@st.cache_data
def load_data():
    df = pd.read_csv("data/marts/orders_margin.csv")
    exp = pd.read_csv("data/raw/experiment_assignment.csv")
    grp_col = [c for c in exp.columns if "group" in c.lower() or "variant" in c.lower() or "arm" in c.lower()][0]
    exp = exp[["customer_id", grp_col]].rename(columns={grp_col: "experiment_group"})
    df = df.merge(exp, on="customer_id", how="left")
    df["experiment_group"] = df["experiment_group"].fillna("unassigned")

    df["ts"] = pd.to_datetime(df["order_ts_ist"])
    df["hour"] = df["ts"].dt.hour
    df["band"] = df["hour"].apply(lambda h: "night" if h < 4 else "day")
    df["post_launch"] = df["ts"] >= LAUNCH
    df["week"] = ((df["ts"] - LAUNCH).dt.days // 7) + 1
    df["on_time"] = (df["delivered_minutes"] <= df["promised_minutes"]).astype(int)

    # Detect margin column
    cm_col = [c for c in ["cm", "cm_val", "cm_order", "margin"] if c in df.columns][0]
    df["cm_val"] = df[cm_col]

    # Load experiment artifacts if present
    try:
        exp_summary = pd.read_csv("data/marts/experiment_summary.csv")
        exp_weekly = pd.read_csv("data/marts/experiment_weekly_lift.csv")
    except Exception:
        exp_summary, exp_weekly = None, None

    return df, exp_summary, exp_weekly

df, exp_summary, exp_weekly = load_data()

# ── Sidebar Filters ────────────────────────────────────────────────────────────

st.markdown("""
<style>
    /* Clean light-slate sidebar background & subtle border */
    [data-testid="stSidebar"] {
        background-color: #F8FAFC;
        border-right: 1px solid #E2E8F0;
    }
    /* Modern slate-indigo pill tags instead of harsh bright red */
    [data-testid="stSidebar"] span[data-baseweb="tag"] {
        background-color: #1E293B !important;
        color: #FFFFFF !important;
        border-radius: 6px !important;
        font-size: 12px !important;
        font-weight: 500 !important;
        padding: 2px 8px !important;
    }
    [data-testid="stSidebar"] span[data-baseweb="tag"] svg {
        fill: #CBD5E1 !important;
    }
    /* Clean widget labels */
    [data-testid="stSidebar"] label p {
        font-size: 13px !important;
        font-weight: 600 !important;
        color: #334155 !important;
    }
    /* Tighter vertical padding in sidebar */
    [data-testid="stSidebar"] .stElementContainer {
        margin-bottom: 0.4rem;
    }
    /* Refined sidebar header */
    .sidebar-brand {
        padding: 6px 0 12px 0;
        border-bottom: 1px solid #E2E8F0;
        margin-bottom: 14px;
    }
    .sidebar-brand h3 {
        margin: 0;
        font-size: 18px;
        color: #0F172A;
        font-weight: 700;
    }
    .sidebar-brand p {
        margin: 2px 0 0 0;
        font-size: 12px;
        color: #64748B;
    }
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
<div class="sidebar-brand">
    <h3>Zippto Night Owl</h3>
    <p>12 AM – 4 AM Profitability Analysis</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.caption("FILTERS")
scope = st.sidebar.radio("Time Scope", ["Since launch (8 weeks)", "All 16 weeks"], index=0)
fdf = df[df["post_launch"]].copy() if scope.startswith("Since launch") else df.copy()

cities = sorted(fdf["city"].dropna().unique())
sel_cities = st.sidebar.multiselect("City", cities, default=cities)

bands = sorted(fdf["band"].dropna().unique())
sel_bands = st.sidebar.multiselect("Hour Band", bands, default=bands)

w_min, w_max = int(fdf["week"].min()), int(fdf["week"].max())
if w_min < w_max:
    sel_week_range = st.sidebar.slider("Week Range", w_min, w_max, (w_min, w_max))
    sel_weeks = list(range(sel_week_range[0], sel_week_range[1] + 1))
else:
    sel_weeks = [w_min]

groups = sorted(fdf["experiment_group"].dropna().unique())
sel_groups = st.sidebar.multiselect("Experiment Group", groups, default=groups)

fdf = fdf[
    fdf["city"].isin(sel_cities)
    & fdf["band"].isin(sel_bands)
    & fdf["week"].isin(sel_weeks)
    & fdf["experiment_group"].isin(sel_groups)
]

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("<h1 style='margin-bottom:0; font-size:2rem; color:#0F172A;'>Zippto Night Owl Dashboard</h1>", unsafe_allow_html=True)
st.caption("Midnight–4 AM IST launch analysis across Bengaluru, Mumbai, Gurugram, and Hyderabad.")

if fdf.empty:
    st.warning("No orders match the current filters. Adjust the sidebar selections.")
    st.stop()

# ── KPI Tiles ──────────────────────────────────────────────────────────────────
total_orders = len(fdf)
total_gmv = fdf["gmv"].sum()
aov = fdf["gmv"].mean()
margin_per_order = fdf["cm_val"].mean()
on_time_pct = fdf["on_time"].mean() * 100

cust_counts = fdf.groupby("customer_id").size()
repeat_rate = (cust_counts >= 2).mean() * 100 if len(cust_counts) else 0.0

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.markdown(kpi_card("Orders", f"{total_orders:,}", "?kpi=orders", "#2563EB", "#EFF6FF"), unsafe_allow_html=True)
c2.markdown(kpi_card("GMV", f"₹{total_gmv/1e6:.2f}M", "?kpi=gmv", "#7C3AED", "#F5F3FF"), unsafe_allow_html=True)
c3.markdown(kpi_card("AOV", f"₹{aov:.2f}", "?kpi=aov", "#0891B2", "#ECFEFF"), unsafe_allow_html=True)
night_cm = fdf.loc[fdf["band"] == "night", "cm_val"].mean()
day_cm = fdf.loc[fdf["band"] == "day", "cm_val"].mean()
delta_parts = []
if pd.notna(night_cm):
    delta_parts.append(f"N: ₹{night_cm:.1f}")
if pd.notna(day_cm):
    delta_parts.append(f"D: ₹{day_cm:.1f}")
c4.markdown(kpi_card("Margin / Order", f"₹{margin_per_order:.2f}", "?kpi=margin", "#EF4444", "#FEF2F2", delta_text=" | ".join(delta_parts) if delta_parts else None), unsafe_allow_html=True)
c5.markdown(kpi_card("Repeat Rate", f"{repeat_rate:.2f}%", "?kpi=repeat", "#10B981", "#ECFDF5"), unsafe_allow_html=True)
c6.markdown(kpi_card("On-Time %", f"{on_time_pct:.2f}%", "?kpi=ontime", "#F59E0B", "#FFFBEB"), unsafe_allow_html=True)



# --- Handle New-Tab KPI Detail View via ?kpi=<name> ---
kpi_param = st.query_params.get("kpi", None)
if kpi_param in {"orders", "gmv", "aov", "margin", "repeat", "ontime"}:
    titles = {
        "orders": "Orders — Detailed Breakdown",
        "gmv": "Net GMV (₹) — Detailed Breakdown",
        "aov": "Average Order Value (₹) — Detailed Breakdown",
        "margin": "Contribution Margin / Order (₹) — Detailed Breakdown",
        "repeat": "Repeat Rate & Customers — Detailed Breakdown",
        "ontime": "On-Time Delivery % — Detailed Breakdown",
    }
    st.markdown(f"<a href='/' target='_self' style='text-decoration:none;font-weight:600;color:#2563EB;'>← Back to Main Dashboard</a>", unsafe_allow_html=True)
    st.title(titles[kpi_param])
    st.caption(f"Filtered view across {len(fdf):,} orders based on your sidebar selections.")

    if kpi_param == "orders":
        bd = fdf.groupby(["city", "band"], as_index=False)["order_id"].count().rename(columns={"city": "City", "band": "Band", "order_id": "Orders"})
        st.dataframe(bd, hide_index=True, use_container_width=True, column_config={"Orders": st.column_config.NumberColumn(format="%d")})
        st.plotly_chart(px.bar(bd, x="City", y="Orders", color="Band", barmode="group", text_auto=True), use_container_width=True)
    elif kpi_param == "gmv":
        bd = fdf.groupby(["city", "band"], as_index=False)["gmv"].sum().rename(columns={"city": "City", "band": "Band", "gmv": "GMV (₹)"})
        st.dataframe(bd, hide_index=True, use_container_width=True, column_config={"GMV (₹)": st.column_config.NumberColumn(format="₹%.0f")})
        st.plotly_chart(px.bar(bd, x="City", y="GMV (₹)", color="Band", barmode="group", text_auto=".2s"), use_container_width=True)
    elif kpi_param == "aov":
        bd = fdf.groupby(["city", "band"], as_index=False)["gmv"].mean().rename(columns={"city": "City", "band": "Band", "gmv": "AOV (₹)"})
        st.dataframe(bd, hide_index=True, use_container_width=True, column_config={"AOV (₹)": st.column_config.NumberColumn(format="₹%.2f")})
        st.plotly_chart(px.bar(bd, x="City", y="AOV (₹)", color="Band", barmode="group", text_auto=".2f"), use_container_width=True)
    elif kpi_param == "margin":
        bd = fdf.groupby(["city", "band"], as_index=False)["cm_val"].mean().rename(columns={"city": "City", "band": "Band", "cm_val": "Margin / Order (₹)"})
        st.dataframe(bd, hide_index=True, use_container_width=True, column_config={"Margin / Order (₹)": st.column_config.NumberColumn(format="₹%.2f")})
        st.plotly_chart(px.bar(bd, x="City", y="Margin / Order (₹)", color="Band", barmode="group", text_auto=".2f"), use_container_width=True)
    elif kpi_param == "repeat":
        bd = fdf.groupby(["city", "band"], as_index=False)["customer_id"].nunique().rename(columns={"city": "City", "band": "Band", "customer_id": "Unique Customers"})
        st.dataframe(bd, hide_index=True, use_container_width=True, column_config={"Unique Customers": st.column_config.NumberColumn(format="%d")})
        st.plotly_chart(px.bar(bd, x="City", y="Unique Customers", color="Band", barmode="group", text_auto=True), use_container_width=True)
    elif kpi_param == "ontime":
        bd = fdf.groupby(["city", "band"], as_index=False)["on_time"].mean()
        bd["On-Time %"] = bd["on_time"] * 100
        bd = bd.rename(columns={"city": "City", "band": "Band"})[["City", "Band", "On-Time %"]]
        st.dataframe(bd, hide_index=True, use_container_width=True, column_config={"On-Time %": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)})
        st.plotly_chart(px.bar(bd, x="City", y="On-Time %", color="Band", barmode="group", text_auto=".1f"), use_container_width=True)

    st.subheader("Full Underlying Data Preview (first 1,000 rows)")
    st.dataframe(fdf.head(1000), use_container_width=True)
    st.download_button("Download Full Filtered CSV", fdf.to_csv(index=False).encode("utf-8"), file_name=f"zippto_{kpi_param}_data.csv", mime="text/csv")
    st.stop()


st.info("**CFO Verdict:** Night orders lose **₹21.52/order** (−₹6.32L over 8 weeks). Free delivery lifted volume +14.85% overall, but faded to **−0.03% by Week 8** while burning an extra **₹19.20/user**. **Recommendation:** End the free-delivery promo and pause/consolidate Hyderabad (−₹52.14) and Gurugram (−₹50.65).")

st.divider()

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["Unit Economics", "Drill-down (City → Store → Hour)", "Experiment & Novelty", "Bonus (Spillover & Forecast)"])

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Contribution Margin per Order by City & Band")
        city_band = fdf.groupby(["city", "band"])["cm_val"].mean().reset_index()
        fig_cb = px.bar(
            city_band, x="city", y="cm_val", color="band", barmode="group",
            labels={"cm_val": "Margin / Order (₹)", "city": "City", "band": "Hour Band"},
            text_auto=".2f"
        )
        fig_cb.update_traces(textangle=0, textposition="outside", texttemplate="₹%{y:.2f}")
        fig_cb.update_layout(
            colorway=["#10B981", "#EF4444"],
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=None),
            yaxis=dict(showgrid=True, gridcolor="#E5E7EB", zeroline=True, zerolinecolor="#6B7280"),
            xaxis=dict(title=None),
            margin=dict(t=40, b=20, l=20, r=20),
        )
        fig_cb.add_hline(y=0, line_dash="dash", line_color="gray")
        st.plotly_chart(fig_cb, width='stretch')

    with col_b:
        st.subheader("Unit Economics Breakdown (Avg ₹ per Order)")
        excl_store = st.checkbox("Exclude fixed night store cost (₹20.61L)", value=False)
        rev_col = "net_revenue" if "net_revenue" in fdf.columns else None
        rider_col = "rider_cost" if "rider_cost" in fdf.columns else None
        pack_col = "packaging" if "packaging" in fdf.columns else None
        store_col = "store_cost_alloc" if "store_cost_alloc" in fdf.columns else ("store_alloc" if "store_alloc" in fdf.columns else None)

        if all([rev_col, rider_col, pack_col, store_col]):
            store_avg = 0.0 if excl_store else fdf[store_col].mean()
            cm_avg = fdf[rev_col].mean() - fdf[rider_col].mean() - fdf[pack_col].mean() - store_avg
            wf = go.Figure(go.Waterfall(
                orientation="v",
                measure=["absolute", "relative", "relative", "relative", "total"],
                x=["Net Revenue", "Rider Cost", "Packaging", "Night Store Cost", "Contribution Margin"],
                y=[fdf[rev_col].mean(), -fdf[rider_col].mean(), -fdf[pack_col].mean(), -store_avg, cm_avg],
                text=[f"₹{fdf[rev_col].mean():.1f}", f"-₹{fdf[rider_col].mean():.1f}", f"-₹{fdf[pack_col].mean():.1f}", f"-₹{store_avg:.1f}", f"₹{cm_avg:.1f}"],
                textposition="outside",
                increasing=dict(marker=dict(color="#10B981")),
                decreasing=dict(marker=dict(color="#EF4444")),
                totals=dict(marker=dict(color="#2563EB")),
                connector=dict(line=dict(color="#9CA3AF", width=1, dash="dot")),
            ))
            wf.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(tickangle=0),
                yaxis=dict(showgrid=True, gridcolor="#E5E7EB"),
                margin=dict(t=30, b=30, l=20, r=20),
            )
            wf.update_layout(yaxis_title="₹ per Order")
            st.plotly_chart(wf, width='stretch')
        else:
            st.info("Cost component columns not found in orders_margin.csv; showing margin by hour.")
            hr_m = fdf.groupby("hour")["cm_val"].mean().reset_index()
            st.plotly_chart(px.bar(hr_m, x="hour", y="cm_val"), width='stretch')

with tab2:
    st.subheader("Store-Level Performance (Filtered)")
    store_tbl = fdf.groupby(["city", "store_id"]).agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        aov=("gmv", "mean"),
        margin_per_order=("cm_val", "mean"),
        on_time_pct=("on_time", lambda s: s.mean() * 100),
    ).reset_index().sort_values("margin_per_order")
    st.dataframe(
        store_tbl,
        width='stretch',
        hide_index=True,
        column_config={
            "city": st.column_config.TextColumn("City"),
            "store_id": st.column_config.TextColumn("Store ID"),
            "orders": st.column_config.NumberColumn("Orders", format="%d"),
            "gmv": st.column_config.NumberColumn("GMV", format="₹%.0f"),
            "aov": st.column_config.NumberColumn("AOV", format="₹%.2f"),
            "margin_per_order": st.column_config.NumberColumn("Margin / Order", format="₹%.2f"),
            "on_time_pct": st.column_config.ProgressColumn("On-Time %", format="%.1f%%", min_value=0, max_value=100),
        },
    )
    st.download_button(
        label="Download Filtered Store CSV",
        data=store_tbl.to_csv(index=False).encode("utf-8"),
        file_name="zippto_filtered_stores.csv",
        mime="text/csv",
    )

    st.subheader("Orders & Margin by Hour of Day (IST)")
    hr_tbl = fdf.groupby("hour").agg(orders=("order_id", "count"), margin_per_order=("cm_val", "mean")).reset_index()
    col_h1, col_h2 = st.columns(2)
    col_h1.plotly_chart(px.bar(hr_tbl, x="hour", y="orders", title="Orders by Hour"), width='stretch')
    col_h2.plotly_chart(px.line(hr_tbl, x="hour", y="margin_per_order", markers=True, title="Margin / Order (₹) by Hour"), width='stretch')

with tab3:
    st.subheader("Free Delivery vs Control: Weekly Lift (Novelty Effect)")
    if exp_weekly is not None:
        fig_lift = px.line(
            exp_weekly, x="week", y="lift_pct", markers=True,
            labels={"week": "Week since Launch", "lift_pct": "Order Lift (%)"},
            title="Free Delivery Order Lift fades from +36.6% (Week 1) to 0% (Week 8)"
        )
        fig_lift.add_hline(y=0, line_dash="dash", line_color="red")
        st.plotly_chart(fig_lift, width='stretch')
    if exp_summary is not None:
        st.subheader("Experiment Summary (95% CIs)")
        def render_exp_summary(df):
            def fmt_num(metric, val):
                m = str(metric).lower()
                if "conversion" in m:
                    return f"{val*100:.2f}%"
                if "aov" in m or "margin" in m:
                    sign = "-" if val < 0 else ""
                    return f"{sign}₹{abs(val):.2f}"
                return f"{val:.4f}"

            rows_html = []
            for _, r in df.iterrows():
                metric = str(r.iloc[0])
                treat, ctrl, diff, lift, ci_l, ci_h, pval = float(r["treat"]), float(r["ctrl"]), float(r["diff"]), float(r["lift_pct"]), float(r["ci_low"]), float(r["ci_high"]), float(r["p_val"])
                is_margin = "margin" in metric.lower()
                is_sig = pval < 0.05

                val_cls = "txt-red" if is_margin and treat < 0 else ""
                diff_cls = "txt-red" if (is_margin and diff < 0) else ("txt-green" if diff > 0 else "")
                lift_cls = "txt-green" if lift > 0 else "txt-red"
                p_str = "< 0.001" if pval < 0.001 else f"p = {pval:.4f}"

                if not is_sig:
                    badge = '<span class="status-pill st-muted">Not Sig.</span>'
                elif is_margin and diff < 0:
                    badge = '<span class="status-pill st-red">Stat. Sig. ▲ Loss Increase</span>'
                else:
                    badge = '<span class="status-pill st-green">Stat. Sig. ★</span>'

                rows_html.append(
                    f"<tr>"
                    f"<td>{metric}</td>"
                    f"<td class='num {val_cls}'>{fmt_num(metric, treat)}</td>"
                    f"<td class='num {val_cls}'>{fmt_num(metric, ctrl)}</td>"
                    f"<td class='num {diff_cls}'>{'+' if diff>0 else ''}{fmt_num(metric, diff)}</td>"
                    f"<td class='num {lift_cls}'>{'+' if lift>0 else ''}{lift:.2f}%</td>"
                    f"<td class='num'>{fmt_num(metric, ci_l)}</td>"
                    f"<td class='num'>{fmt_num(metric, ci_h)}</td>"
                    f"<td class='num'>{p_str}</td>"
                    f"<td style='text-align:right;'>{badge}</td>"
                    f"</tr>"
                )

            html = f"""
            <div class="exp-card">
                <div class="exp-header">
                    <div class="exp-title">Experiment Summary (95% Confidence Intervals) <span class="exp-badge">8-WEEK A/B TEST</span></div>
                </div>
                <div class="kpi-pills">
                    <span class="pill pill-neutral">👥 Sample Size: 316.98K Orders</span>
                    <span class="pill pill-green">↗ Orders Lift: +14.85% (Sig.)</span>
                    <span class="pill pill-red">$ Margin Impact: -₹24.64/Order (Sig.)</span>
                </div>
                <table class="exp-table">
                    <thead>
                        <tr>
                            <th>Metric</th>
                            <th class="num">Free Delivery</th>
                            <th class="num">Control</th>
                            <th class="num">Diff</th>
                            <th class="num">Lift %</th>
                            <th class="num">CI Low</th>
                            <th class="num">CI High</th>
                            <th class="num">p-value</th>
                            <th style="text-align:right;">Status</th>
                        </tr>
                    </thead>
                    <tbody>{''.join(rows_html)}</tbody>
                </table>
            </div>
            """
            st.markdown(html, unsafe_allow_html=True)

        render_exp_summary(exp_summary)
        # Keep CSV download right below the card
        st.download_button("Export Experiment Summary CSV", exp_summary.to_csv(index=False).encode("utf-8"), file_name="experiment_summary.csv", mime="text/csv")


with tab4:
    st.subheader("Bonus 1: Do Night Users Order More During the Day?")
    try:
        sp = pd.read_csv("data/marts/bonus_day_spillover.csv")
        st.dataframe(
            sp,
            width='stretch',
            hide_index=True,
            column_config={
                "segment": st.column_config.TextColumn("Segment"),
                "users": st.column_config.NumberColumn("Users", format="%d"),
                "pre_day_orders_per_user": st.column_config.NumberColumn("Pre-Launch Day/User", format="%.2f"),
                "post_day_orders_per_user": st.column_config.NumberColumn("Post-Launch Day/User", format="%.2f"),
                "change_vs_pre": st.column_config.NumberColumn("Change", format="%+.2f"),
            },
        )
        fig_sp = px.bar(
            sp.melt(id_vars="segment", value_vars=["pre_day_orders_per_user", "post_day_orders_per_user"]),
            x="segment", y="value", color="variable", barmode="group",
            labels={"value": "Day Orders / User", "variable": "Period", "segment": "Segment"},
            text_auto=".2f"
        )
        st.plotly_chart(fig_sp, width='stretch')
    except Exception:
        st.info("Run `python src/bonus.py` to generate Bonus 1 data.")

    st.subheader("Bonus 2: 4-Week Night Demand Forecast (Weeks 9–12)")
    try:
        fc = pd.read_csv("data/marts/bonus_night_forecast.csv")
        fig_fc = px.line(
            fc, x="week", y="orders", color="city", line_dash="type", markers=True,
            labels={"week": "Week since Launch", "orders": "Night Orders", "city": "City", "type": "Actual / Forecast"}
        )
        st.plotly_chart(fig_fc, width='stretch')
        fc_tot = fc[fc["type"] == "Forecast"].groupby("city")["orders"].sum().reset_index()
        st.dataframe(
            fc_tot,
            width='stretch',
            hide_index=True,
            column_config={
                "city": st.column_config.TextColumn("City"),
                "forecast_orders": st.column_config.NumberColumn("Projected Orders (Wk 9-12)", format="%d"),
            },
        )
    except Exception:
        st.info("Run `python src/bonus.py` to generate Bonus 2 data.")
