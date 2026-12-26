"""
Zippto Night Owl — Interactive Executive Dashboard (Streamlit)
==============================================================
Satisfies M5 (Dashboard: orders, GMV, AOV, margin/order, repeat rate, on-time %,
filtered by city, hour band, week, and experiment group, with drill-down)
PLUS Experiment Readout (M4), 12-Question Key (M3), 4-Week Forecast &
a zero-API-key "Ask the Data" tab (Bonus).

Run locally:
    streamlit run app.py
"""

from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


# ---------------------------------------------------------------------------
# Page Setup & Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------------
# Visual system: readable typography, spacing, and accessible contrast
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    :root {
        --ink: #F4F7FB;
        --muted: #B8C4D4;
        --panel: #182332;
        --accent: #42B4A6;
    }
    .block-container {
        max-width: 1600px;
        padding-top: 1.7rem;
        padding-bottom: 3rem;
    }
    h1 { font-size: clamp(1.9rem, 3vw, 2.65rem) !important; line-height: 1.18 !important; }
    h2 { font-size: 1.65rem !important; margin-top: 1.2rem !important; }
    h3 { font-size: 1.25rem !important; }
    p, li, label, .stMarkdown { line-height: 1.55; }
    [data-testid="stMetric"] {
        background: rgba(35, 49, 66, 0.72);
        border: 1px solid rgba(160, 180, 200, 0.18);
        border-radius: 14px;
        padding: 15px 16px;
        min-height: 116px;
    }
    [data-testid="stMetricLabel"] { font-size: 0.92rem !important; color: #C7D2E0 !important; }
    [data-testid="stMetricValue"] { font-size: clamp(1.45rem, 2vw, 2rem) !important; }
    [data-testid="stSidebar"] { min-width: 315px; }
    [data-testid="stSidebar"] .block-container { padding-top: 1.5rem; }
    div[data-testid="stTabs"] button { font-size: 0.96rem; font-weight: 600; }
    div[data-testid="stDataFrame"] { border: 1px solid rgba(160,180,200,.18); border-radius: 10px; }
    .stButton button, .stDownloadButton button {
        border-radius: 10px;
        font-weight: 600;
    }
    .section-note {
        color: #B8C4D4;
        font-size: 0.92rem;
    }
    @media (max-width: 900px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        [data-testid="stSidebar"] { min-width: 0; }
    }
</style>
""", unsafe_allow_html=True)


ROOT = Path(__file__).resolve().parent


def find_data_file(filename: str) -> Path:
    """
    Locate a project CSV without assuming one fixed folder layout.

    Search order:
      1. Project root
      2. data/dashboard
      3. outputs/tables
      4. Any other subfolder under the project root

    The search is limited to this project directory; it does not scan the
    whole computer or OneDrive.
    """
    preferred_locations = [
        ROOT / filename,
        ROOT / "data" / "dashboard" / filename,
        ROOT / "outputs" / "tables" / filename,
    ]

    for candidate in preferred_locations:
        if candidate.is_file():
            return candidate

    ignored_parts = {".git", ".venv", "venv", "__pycache__"}
    matches = [
        candidate
        for candidate in ROOT.rglob(filename)
        if candidate.is_file()
        and not any(part in ignored_parts for part in candidate.parts)
    ]

    if matches:
        # Prefer the shortest path if a duplicate filename exists.
        return sorted(matches, key=lambda p: len(p.parts))[0]

    searched = [
        str(ROOT / filename),
        str(ROOT / "data" / "dashboard" / filename),
        str(ROOT / "outputs" / "tables" / filename),
        f"other subfolders inside {ROOT}",
    ]
    raise FileNotFoundError(
        f"Required file '{filename}' was not found. "
        f"Checked: " + "; ".join(searched)
    )


BAND_ORDER = [
    "Night (00-04)",
    "Morning (06-12)",
    "Afternoon (12-18)",
    "Evening (18-22)",
    "Late Eve (22-24)",
]

C_RED = "#C84B31"
C_TEAL = "#1F7A8C"
C_GREEN = "#2A9D8F"
C_AMBER = "#E09F3E"
C_SLATE = "#334155"


# Consistent Plotly styling across all charts.
px.defaults.template = "plotly_dark"
px.defaults.width = None

def polish_chart(fig, height=410):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        autosize=True,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", size=13, color="#E8EEF6"),
        title=dict(font=dict(size=18, color="#F4F7FB"), x=0.02, xanchor="left"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=45, r=35, t=75, b=55),
        hoverlabel=dict(bgcolor="#172333", font_size=13, font_color="#FFFFFF"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(180,195,215,0.12)", zerolinecolor="rgba(180,195,215,0.25)")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(180,195,215,0.12)", zerolinecolor="rgba(180,195,215,0.25)")
    return fig


@st.cache_data(show_spinner="Loading dashboard data...")
def load_data():
    required_files = {
        "orders": "orders_agg.csv",
        "customers": "customer_orders_since_launch.csv",
        "store_weeks": "store_weeks_night.csv",
        "assigned": "assigned_users.csv",
        "q12_answers": "answer_table_12_questions.csv",
        "m4_readout": "m4_experiment_full_readout.csv",
        "m4_weekly": "m4_experiment_weekly_novelty.csv",
        "bonus1": "bonus1_night_users_day_orders.csv",
        "bonus2": "bonus2_night_demand_forecast_4wk.csv",
        "scenarios": "profitability_scenarios.csv",
    }

    # Resolve all paths first so a missing file produces one clear error.
    paths = {
        key: find_data_file(filename)
        for key, filename in required_files.items()
    }

    data = {
        key: pd.read_csv(path)
        for key, path in paths.items()
    }

    return (
        data["orders"],
        data["customers"],
        data["store_weeks"],
        data["assigned"],
        data["q12_answers"],
        data["m4_readout"],
        data["m4_weekly"],
        data["bonus1"],
        data["bonus2"],
        data["scenarios"],
    )


try:
    (
        orders_all, cust_launch, store_weeks, assigned_df,
        q12_df, m4_df, m4_wk, b1_df, b2_df, scen_df
    ) = load_data()
except FileNotFoundError as exc:
    st.error("A required dashboard data file is missing.")
    st.code(str(exc))
    st.info(
        "Keep the CSV files inside this project folder. They can be in the "
        "project root, data/dashboard, outputs/tables, or another subfolder."
    )
    st.stop()

# Sidebar Filters (all 4 required filters + post-launch toggle)
st.sidebar.title("🦉 Filters")
st.sidebar.caption("Filter every KPI and chart below. Default view = since launch (Weeks 9–16).")

scope = st.sidebar.radio(
    "Date Scope",
    ["Since Launch (Wks 9–16)", "All 16 Weeks"],
    index=0,
)

if scope == "Since Launch (Wks 9–16)":
    base_ord = orders_all.loc[orders_all["is_since_launch"] == True].copy()
    avail_weeks = sorted(base_ord["week_num"].unique().tolist())
else:
    base_ord = orders_all.copy()
    avail_weeks = sorted(base_ord["week_num"].unique().tolist())

all_cities = sorted(base_ord["city"].unique().tolist())
sel_cities = st.sidebar.multiselect("City", all_cities, default=all_cities)

avail_bands = [b for b in BAND_ORDER if b in base_ord["hour_band"].unique()]
sel_bands = st.sidebar.multiselect("Hour Band (IST)", avail_bands, default=avail_bands)

sel_weeks = st.sidebar.multiselect(
    "Week # (Launch = Wk 9)",
    avail_weeks,
    default=avail_weeks,
    format_func=lambda w: f"Wk {w}",
)

all_groups = sorted(base_ord["experiment_group"].unique().tolist())
sel_groups = st.sidebar.multiselect("Experiment Group", all_groups, default=all_groups)

# Apply filters safely
if not sel_cities or not sel_bands or not sel_weeks or not sel_groups:
    st.warning("Please select at least one option in each sidebar filter.")
    st.stop()

f_ord = base_ord[
    base_ord["city"].isin(sel_cities)
    & base_ord["hour_band"].isin(sel_bands)
    & base_ord["week_num"].isin(sel_weeks)
    & base_ord["experiment_group"].isin(sel_groups)
].copy()

# Compute exact fixed night store cost for selected cities/weeks ONLY if Night (00-04) is included
include_night = "Night (00-04)" in sel_bands
if include_night:
    f_sw = store_weeks[
        store_weeks["city"].isin(sel_cities)
        & store_weeks["week_num"].isin(sel_weeks)
    ]
    # Scale fixed store cost proportionally if filtering to a single experiment group (50/50 split)
    assigned_sel = assigned_df[
        assigned_df["city"].isin(sel_cities) & assigned_df["experiment_group"].isin(sel_groups)
    ]["assigned_users"].sum()
    assigned_city_total = assigned_df[assigned_df["city"].isin(sel_cities)]["assigned_users"].sum()
    grp_share = (assigned_sel / assigned_city_total) if assigned_city_total > 0 else 1.0
    fixed_store_cost_total = f_sw["fixed_store_cost"].sum() * grp_share
else:
    fixed_store_cost_total = 0.0

# Repeat rate on filtered post-launch customer table
f_cust = cust_launch[
    cust_launch["city"].isin(sel_cities)
    & cust_launch["hour_band"].isin(sel_bands)
    & cust_launch["week_num"].isin(sel_weeks)
    & cust_launch["experiment_group"].isin(sel_groups)
]
cust_order_counts = f_cust.groupby("customer_id")["orders"].sum()
repeat_rate = ((cust_order_counts >= 2).mean() * 100) if len(cust_order_counts) > 0 else 0.0

# Aggregate headline KPIs
tot_orders = int(f_ord["orders"].sum())
tot_gmv = f_ord["gross_gmv"].sum()
tot_net_gmv = f_ord["net_gmv"].sum()
tot_ref_gmv = f_ord["refunded_gmv"].sum()
aov = (tot_gmv / tot_orders) if tot_orders > 0 else 0.0
on_time_pct = (f_ord["on_time_orders"].sum() / tot_orders * 100) if tot_orders > 0 else 0.0
refund_pct = (tot_ref_gmv / tot_gmv * 100) if tot_gmv > 0 else 0.0
tot_cm_var = f_ord["cm_before_store"].sum()
tot_cm_net = tot_cm_var - fixed_store_cost_total
cm_per_order = (tot_cm_net / tot_orders) if tot_orders > 0 else 0.0

# ---------------------------------------------------------------------------
# Header & Global KPI Bar
# ---------------------------------------------------------------------------
st.title("🦉 Zippto Night Owl Analytics")
st.subheader("Are late-night orders making or losing money?")
st.info(
    "**Headline finding (night-specific, Weeks 9–16):** Night orders lose "
    "**₹21.52 per order (₹6.32L over 8 weeks)** in the baseline analysis. "
    "The free-delivery lift also fades from **+36.6% in Week 9 to approximately 0% in Week 16**. "
    "Use the filters below to explore how the selected data changes."
)
st.caption(
    "Scope note: the KPI cards below reflect your current selections across all selected hour bands. "
    "The headline finding above is the fixed night-specific baseline result."
)

k1, k2, k3 = st.columns(3)
k4, k5, k6 = st.columns(3)

k1.metric("Delivered orders", f"{tot_orders:,}", help="Total delivered orders in the current selection.")
k2.metric("Net GMV", f"₹{tot_net_gmv/1e6:.2f}M", f"Gross ₹{tot_gmv/1e6:.2f}M",
          help="Net and gross gross merchandise value for the selected data.")
k3.metric("Average order value", f"₹{aov:,.0f}", help="Gross GMV divided by delivered orders.")
k4.metric("Margin per order", f"₹{cm_per_order:+.2f}", f"Total ₹{tot_cm_net/1e5:+.2f}L",
          delta_color="normal" if cm_per_order >= 0 else "inverse",
          help="Contribution margin after allocated fixed night-store costs.")
k5.metric("Repeat rate (2+)", f"{repeat_rate:.1f}%",
          f"{len(cust_order_counts):,} customers" if scope.startswith("Since") else "Post-launch base",
          help="Share of customers with at least two orders in the filtered customer table.")
k6.metric("On-time delivery", f"{on_time_pct:.1f}%", f"Refund {refund_pct:.2f}%",
          help="On-time delivered orders and refunded GMV as a share of gross GMV.")

if len(sel_groups) == 1 and include_night:
    st.caption(
        "Note: When filtering Night (00-04) to a single experiment group, fixed night store cost is allocated "
        "proportionally by that group's share of assigned users in the selected cities."
    )

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview & Drill-Down",
    "💰 Unit Economics (M2)",
    "🧪 A/B Experiment (M4)",
    "📈 Forecast & Scenarios",
    "❓ 12 Questions & Ask Data",
])

# === TAB 1: OVERVIEW & DRILL-DOWN ===
with tab1:
    c_left, c_right = st.columns(2)
    # Trend by week
    wk_df = (
        f_ord.groupby(["week_num", "week_start_ist", "period"], as_index=False)
        .agg(orders=("orders", "sum"), net_gmv=("net_gmv", "sum"))
        .sort_values("week_num")
    )
    fig_wk = px.bar(
        wk_df,
        x="week_start_ist",
        y="orders",
        color="period",
        color_discrete_map={"day": C_TEAL, "night": C_RED},
        title="Weekly Delivered Orders (Filtered)",
        labels={"week_start_ist": "Week Start (IST)", "orders": "Orders", "period": "Period"},
    )
    polish_chart(fig_wk, 420)
    fig_wk.update_layout(legend_title_text="Period")
    c_left.plotly_chart(fig_wk, use_container_width=True)
    with c_left:
        if st.checkbox("Show weekly data", key="show_weekly_data"):
            st.dataframe(wk_df, hide_index=True, use_container_width=True)
            st.download_button(
                "Download weekly summary",
                wk_df.to_csv(index=False).encode("utf-8"),
                "weekly_orders_summary.csv",
                "text/csv",
                key="download_weekly_summary",
            )

    # City breakdown
    city_df = (
        f_ord.groupby("city", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gross_gmv=("gross_gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            on_time_orders=("on_time_orders", "sum"),
            cm_before_store=("cm_before_store", "sum"),
        )
    )
    city_fixed = {}
    if include_night:
        for ct in city_df["city"]:
            ct_sw = store_weeks[(store_weeks["city"] == ct) & (store_weeks["week_num"].isin(sel_weeks))]["fixed_store_cost"].sum()
            ct_sel = assigned_df[(assigned_df["city"] == ct) & (assigned_df["experiment_group"].isin(sel_groups))]["assigned_users"].sum()
            ct_tot = assigned_df[assigned_df["city"] == ct]["assigned_users"].sum()
            city_fixed[ct] = ct_sw * (ct_sel / ct_tot if ct_tot > 0 else 1.0)
    city_df["fixed_store_cost"] = city_df["city"].map(lambda c: city_fixed.get(c, 0.0))
    city_df["cm_per_order"] = (city_df["cm_before_store"] - city_df["fixed_store_cost"]) / city_df["orders"]
    city_df["on_time_pct"] = city_df["on_time_orders"] / city_df["orders"] * 100
    city_df = city_df.sort_values("cm_per_order", ascending=True)

    city_metric_label = st.selectbox(
        "City comparison metric",
        ["Contribution margin / order", "Delivered orders", "Average order value", "On-time delivery"],
        key="city_metric_choice",
        help="Change the measure shown in the city comparison chart.",
    )
    city_metric_map = {
        "Contribution margin / order": ("cm_per_order", "CM / Order (₹)"),
        "Delivered orders": ("orders", "Delivered orders"),
        "Average order value": ("gross_gmv", "Gross GMV (₹)"),
        "On-time delivery": ("on_time_pct", "On-time delivery (%)"),
    }
    city_col, city_axis = city_metric_map[city_metric_label]
    if city_metric_label == "Average order value":
        city_df["chart_value"] = city_df["gross_gmv"] / city_df["orders"]
        city_axis = "Average order value (₹)"
    else:
        city_df["chart_value"] = city_df[city_col]

    fig_city = px.bar(
        city_df.sort_values("chart_value", ascending=True),
        x="chart_value",
        y="city",
        orientation="h",
        color="chart_value",
        color_continuous_scale=["#C84B31", "#E09F3E", "#2A9D8F"],
        color_continuous_midpoint=0 if city_metric_label == "Contribution margin / order" else None,
        title=f"{city_metric_label} by city",
        labels={"chart_value": city_axis, "city": "City"},
        hover_data={"orders": ":,", "cm_per_order": ":.2f", "on_time_pct": ":.1f", "chart_value": ":.2f"},
    )
    polish_chart(fig_city, 420)
    fig_city.update_layout(coloraxis_showscale=False)
    c_right.plotly_chart(fig_city, use_container_width=True)
    with c_right:
        if st.checkbox("Show city data", key="show_city_data"):
            st.dataframe(
                city_df[["city", "orders", "gross_gmv", "net_gmv", "cm_per_order", "on_time_pct"]]
                .rename(columns={"city": "City", "orders": "Orders", "gross_gmv": "Gross GMV",
                                 "net_gmv": "Net GMV", "cm_per_order": "CM / Order (₹)",
                                 "on_time_pct": "On-time (%)"}),
                hide_index=True,
                use_container_width=True,
            )

    # Interactive Drill-Down: City -> Store -> Hour Band
    st.subheader("🔍 Interactive Drill-Down: City → Store → Hour Band")
    drill_city = st.selectbox("Select a city to drill down into individual stores", sorted(f_ord["city"].unique().tolist()))
    d_ord = f_ord[f_ord["city"] == drill_city]
    store_df = (
        d_ord.groupby("store_id", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gross_gmv=("gross_gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            cm_before_store=("cm_before_store", "sum"),
            on_time_orders=("on_time_orders", "sum"),
        )
    )
    if include_night:
        sw_city = store_weeks[(store_weeks["city"] == drill_city) & (store_weeks["week_num"].isin(sel_weeks))].groupby("store_id")["fixed_store_cost"].sum()
        ct_sel = assigned_df[(assigned_df["city"] == drill_city) & (assigned_df["experiment_group"].isin(sel_groups))]["assigned_users"].sum()
        ct_tot = assigned_df[assigned_df["city"] == drill_city]["assigned_users"].sum()
        ratio = ct_sel / ct_tot if ct_tot > 0 else 1.0
        store_df["fixed_store_cost"] = store_df["store_id"].map(sw_city).fillna(0.0) * ratio
    else:
        store_df["fixed_store_cost"] = 0.0
    store_df["total_cm"] = store_df["cm_before_store"] - store_df["fixed_store_cost"]
    store_df["cm_per_order"] = store_df["total_cm"] / store_df["orders"]
    store_df["aov"] = store_df["gross_gmv"] / store_df["orders"]
    store_df["on_time_pct"] = store_df["on_time_orders"] / store_df["orders"] * 100
    store_df = store_df.sort_values("cm_per_order", ascending=True)

    d_left, d_right = st.columns([1.2, 1])
    fig_store = px.bar(
        store_df,
        x="store_id",
        y="cm_per_order",
        color="cm_per_order",
        color_continuous_scale=["#8E2A1A", "#C84B31", "#F2D0A4", "#2A9D8F"],
        color_continuous_midpoint=0,
        title=f"Store-Level CM / Order in {drill_city}",
        labels={"cm_per_order": "CM / Order (₹)", "store_id": "Store ID"},
    )
    polish_chart(fig_store, 400)
    fig_store.update_layout(coloraxis_showscale=False)
    d_left.plotly_chart(fig_store, use_container_width=True)

    sel_store = d_right.selectbox("Drill deeper into a store's hour bands", sorted(store_df["store_id"].tolist()))
    st_band = (
        d_ord[d_ord["store_id"] == sel_store]
        .groupby("hour_band", as_index=False)
        .agg(orders=("orders", "sum"), avg_gmv=("gross_gmv", "sum"), cm_var=("cm_before_store", "sum"))
    )
    st_band["aov"] = st_band["avg_gmv"] / st_band["orders"]
    st_band["var_cm_per_order"] = st_band["cm_var"] / st_band["orders"]
    st_band["_o"] = st_band["hour_band"].map({b: i for i, b in enumerate(BAND_ORDER)})
    st_band = st_band.sort_values("_o").drop(columns=["_o"])
    d_right.dataframe(
        st_band[["hour_band", "orders", "aov", "var_cm_per_order"]].rename(
            columns={"hour_band": "Hour Band", "orders": "Orders", "aov": "AOV (₹)", "var_cm_per_order": "Var CM/Ord (₹)"}
        ),
        hide_index=True,
        use_container_width=True,
    )

# === TAB 2: UNIT ECONOMICS (M2) ===
with tab2:
    st.subheader("Contribution Margin Build-Up by Hour Band & City (Since Launch)")
    ue_ord = orders_all[orders_all["is_since_launch"] == True]
    hb = (
        ue_ord.groupby("hour_band", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gmv=("gross_gmv", "sum"),
            discount=("discount", "sum"),
            delivery_fee=("delivery_fee", "sum"),
            net_revenue=("net_revenue", "sum"),
            rider_cost=("rider_cost", "sum"),
            packaging_cost=("packaging_cost", "sum"),
            cm_before_store=("cm_before_store", "sum"),
        )
    )
    tot_night_fixed = store_weeks["fixed_store_cost"].sum()
    hb["store_cost"] = np.where(hb["hour_band"] == "Night (00-04)", tot_night_fixed, 0.0)
    hb["avg_gmv"] = hb["gmv"] / hb["orders"]
    hb["avg_net_rev"] = hb["net_revenue"] / hb["orders"]
    hb["avg_rider"] = hb["rider_cost"] / hb["orders"]
    hb["avg_pkg"] = hb["packaging_cost"] / hb["orders"]
    hb["avg_store"] = hb["store_cost"] / hb["orders"]
    hb["cm_per_order"] = (hb["cm_before_store"] - hb["store_cost"]) / hb["orders"]
    hb["_o"] = hb["hour_band"].map({b: i for i, b in enumerate(BAND_ORDER)})
    hb = hb.sort_values("_o").drop(columns=["_o"])

    st.caption("Per-order economics for each hour band. Scroll horizontally if needed.")
    st.dataframe(
        hb[["hour_band", "orders", "avg_gmv", "avg_net_rev", "avg_rider", "avg_pkg", "avg_store", "cm_per_order"]].round(2).rename(
            columns={
                "hour_band": "Hour Band",
                "orders": "Orders",
                "avg_gmv": "AOV (₹)",
                "avg_net_rev": "Net Rev/Ord (₹)",
                "avg_rider": "Rider/Ord (₹)",
                "avg_pkg": "Pkg/Ord (₹)",
                "avg_store": "Store Fixed/Ord (₹)",
                "cm_per_order": "Net CM/Ord (₹)",
            }
        ),
        hide_index=True,
        use_container_width=True,
    )

    # Heatmap city x hour band
    hm = (
        ue_ord.groupby(["city", "hour_band"], as_index=False)
        .agg(orders=("orders", "sum"), cm_before_store=("cm_before_store", "sum"))
    )
    city_fixed_all = store_weeks.groupby("city")["fixed_store_cost"].sum().to_dict()
    hm["store_cost"] = np.where(hm["hour_band"] == "Night (00-04)", hm["city"].map(city_fixed_all), 0.0)
    hm["cm_per_order"] = (hm["cm_before_store"] - hm["store_cost"]) / hm["orders"]
    hm_piv = hm.pivot(index="city", columns="hour_band", values="cm_per_order")[BAND_ORDER]

    fig_hm = px.imshow(
        hm_piv,
        text_auto="+.0f",
        color_continuous_scale=["#8E2A1A", "#C84B31", "#F2D0A4", "#2A9D8F", "#1B6B5F"],
        color_continuous_midpoint=0,
        title="Net Contribution Margin per Order (₹): City × Hour Band",
        aspect="auto",
    )
    polish_chart(fig_hm, 430)
    st.plotly_chart(fig_hm, use_container_width=True)

# === TAB 3: A/B EXPERIMENT (M4) ===
with tab3:
    st.subheader("Free Delivery vs. Control A/B Test (Intention-to-Treat, n = 42,000)")
    c1, c2, c3 = st.columns(3)
    c1.success("**SRM Check:** χ² = 0.92, p = 0.34 ✅ Balanced")
    c2.success("**City Balance:** p = 0.49 ✅ Balanced")
    c3.success("**Pre-Launch Orders:** p = 0.83 ✅ Balanced")

    disp_m4 = m4_df.copy()
    disp_m4["p_value_fmt"] = disp_m4["p_value"].map(lambda p: "< 0.0001" if p < 1e-4 else f"{p:.4f}")
    st.dataframe(
        disp_m4[["metric", "control", "free_delivery", "diff_free_minus_ctrl", "ci_95_low", "ci_95_high", "pct_lift", "p_value_fmt", "significant_5pct"]].round(4).rename(
            columns={
                "metric": "Metric",
                "control": "Control (₹25)",
                "free_delivery": "Free Del (₹0)",
                "diff_free_minus_ctrl": "Diff (Free−Ctrl)",
                "ci_95_low": "95% CI Low",
                "ci_95_high": "95% CI High",
                "pct_lift": "% Lift",
                "p_value_fmt": "p-value",
                "significant_5pct": "Sig (5%)",
            }
        ),
        hide_index=True,
        use_container_width=True,
    )

    st.markdown("### 🚨 Key Discovery: Severe Novelty Decay Over Weeks 9–16")
    st.markdown(
        "Free delivery's apparent **+14.85%** overall lift **collapsed from +36.6% in Week 9 to -0.03% (literally zero!) in Week 16** "
        "(`slope = -4.26 pp/week`, `R² = 0.814`, `p = 0.0022`)."
    )
    piv_w = m4_wk.pivot(index=["week_num", "week_start_ist"], columns="experiment_group", values="orders_per_user").reset_index()
    piv_w["pct_lift"] = (piv_w["free_delivery"] - piv_w["control"]) / piv_w["control"] * 100
    cl, cr = st.columns(2)
    fig_nov1 = px.line(
        m4_wk,
        x="week_start_ist",
        y="orders_per_user",
        color="experiment_group",
        markers=True,
        color_discrete_map={"control": C_GREEN, "free_delivery": C_AMBER},
        title="Weekly Night Orders per Assigned User",
        labels={"week_start_ist": "Week Start", "orders_per_user": "Orders / User / Wk"},
    )
    polish_chart(fig_nov1, 400)
    cl.plotly_chart(fig_nov1, use_container_width=True)

    fig_nov2 = px.bar(
        piv_w,
        x="week_start_ist",
        y="pct_lift",
        title="Weekly % Lift Decay (Free Delivery vs. Control)",
        labels={"week_start_ist": "Week Start", "pct_lift": "% Lift"},
        text=piv_w["pct_lift"].map(lambda v: f"{v:+.1f}%"),
        color_discrete_sequence=[C_TEAL],
    )
    fig_nov2.update_traces(textposition="outside")
    polish_chart(fig_nov2, 400)
    fig_nov2.update_layout(yaxis_range=[-5, 44])
    cr.plotly_chart(fig_nov2, use_container_width=True)

# === TAB 4: FORECAST & SCENARIOS ===
with tab4:
    st.subheader("Path to Profitability (8-Week Scenarios)")
    fig_sc = px.bar(
        scen_df,
        x="net_cm_8wk_inr",
        y="scenario",
        orientation="h",
        color="net_cm_8wk_inr",
        color_continuous_scale=["#8E2A1A", "#C84B31", "#F2D0A4", "#2A9D8F"],
        color_continuous_midpoint=0,
        text=scen_df["net_cm_8wk_inr"].map(lambda v: f"₹{v/1e5:+.2f}L"),
        title="8-Week Night Contribution Margin by Strategic Option",
        labels={"net_cm_8wk_inr": "8-Week Net CM (₹)", "scenario": ""},
    )
    polish_chart(fig_sc, 420)
    fig_sc.update_layout(coloraxis_showscale=False, yaxis={"categoryorder": "array", "categoryarray": scen_df["scenario"].tolist()[::-1]})
    fig_sc.update_traces(textposition="outside")
    st.plotly_chart(fig_sc, use_container_width=True)

    fc_col, b1_col = st.columns([1.2, 1])
    with fc_col:
        st.markdown("#### Bonus: 4-Week Night Demand Forecast (Wks 17–20)")
        fig_fc = go.Figure()
        fig_fc.add_trace(go.Scatter(
            x=b2_df["week_start_ist"], y=b2_df["pi_95_high"], mode="lines", line=dict(width=0), showlegend=False
        ))
        fig_fc.add_trace(go.Scatter(
            x=b2_df["week_start_ist"], y=b2_df["pi_95_low"], mode="lines", line=dict(width=0),
            fill="tonexty", fillcolor="rgba(200,75,49,0.18)", name="95% Prediction Interval"
        ))
        fig_fc.add_trace(go.Scatter(
            x=b2_df["week_start_ist"], y=b2_df["forecast_orders"], mode="lines+markers+text",
            text=b2_df["forecast_orders"].map(lambda v: f"{v:,}"), textposition="top center",
            line=dict(color=C_RED, width=3, dash="dash"), name="OLS Forecast"
        ))
        fig_fc.add_hline(y=3413, line_dash="dot", line_color=C_GREEN, annotation_text="Control steady-state (~3,413/wk)")
        polish_chart(fig_fc, 400)
        fig_fc.update_layout(yaxis_title="Weekly night orders", yaxis_range=[2800, 3900])
        st.plotly_chart(fig_fc, use_container_width=True)

    with b1_col:
        st.markdown("#### Bonus: Do Night Users Order More by Day?")
        st.dataframe(b1_df.round(3), hide_index=True, use_container_width=True)
        st.info("**Verdict: No strong halo effect.** Diff-in-Diff = **-0.053 orders/user** (95% CI `[-0.114, +0.008]`, `p = 0.089`). Post-launch day order rates are virtually identical (`3.44` vs `3.44`).")

# === TAB 5: 12 QUESTIONS & ASK THE DATA ===
with tab5:
    st.subheader("Official 12 Business Questions (SQL + Python Verified)")
    st.dataframe(q12_df, hide_index=True, use_container_width=True)
    st.download_button(
        "⬇️ Download 12-question answer table",
        q12_df.to_csv(index=False).encode("utf-8"),
        "zippto_12_business_questions.csv",
        "text/csv",
    )

    st.divider()
    st.subheader("💬 Ask the Data (Zero-API-Key Instant Lookup)")
    st.caption("Ask about profitability, city performance, free delivery, novelty decay, refunds, data quality, repeat rate or the forecast. This is a keyword-based lookup over the project findings, not a generative AI model.")
    prompt = st.text_input("Ask a question about Zippto Night Owl:", placeholder="e.g., Are night orders losing money? Which city is worst?")
    if prompt:
        ql = prompt.lower()
        if any(k in ql for k in ["lose", "loss", "make", "profit", "margin", "cm"]):
            st.success("Night orders **lose -₹21.52/order (-₹6.32L over 8 weeks)**. Day orders **make +₹97.17/order (+₹14.03M)**. Ending free delivery + focusing on Bengaluru & Mumbai flips night ops to **+₹0.69L profit / 8 weeks**.")
        elif any(k in ql for k in ["city", "worst", "hyderabad", "gurugram", "bengaluru", "mumbai"]):
            st.success("**Hyderabad** has the most negative CM/night order (**-₹52.14/ord**, `-₹2.64L`), followed by **Gurugram** (**-₹50.65/ord**, `-₹2.65L`), **Mumbai** (**-₹9.41/ord**), and **Bengaluru** (**-₹1.77/ord**, almost break-even!).")
        elif any(k in ql for k in ["experiment", "free", "delivery", "novelty", "lift", "a/b"]):
            st.success("Overall 8-week lift was **+14.85%** (`0.7467` vs `0.6501` orders/user, `p = 1.66×10⁻¹⁰`), **HOWEVER** lift decayed from **+36.6% (Wk 9) → 0.0% (Wk 16)** (`p = 0.0022`). Waiving ₹25 also cut variable CM/user by **-31.0%** (`-₹2.55L` less profit).")
        elif any(k in ql for k in ["refund"]):
            st.success("Refund rate (GMV %): **Night = 2.72%**, **Day = 1.81%** (linked to parent delivered orders — avoids misreporting Night as 3.71%!).")
        elif any(k in ql for k in ["duplicate", "utc", "clean", "quality"]):
            st.success("Removed **3,702 duplicate `order_id` rows** (vs. 1,133 exact copies), **900 post-dedup test rows**, standardized **13 city spellings → 4**, and converted **102,224 UTC rows** to IST (preventing **15,484** midnight classification errors!).")
        elif any(k in ql for k in ["repeat", "habit", "sticky"]):
            st.success("Night repeat rate is **85.72%** (`7,687 / 8,968` night customers placed 2+ night orders since launch).")
        elif any(k in ql for k in ["forecast", "next", "predict"]):
            st.success("4-week linear forecast projects night orders moving from **3,537 (Wk 16)** toward **3,436 → 3,281/wk (Wks 17–20)** as free-delivery novelty fades toward the **~3,413/wk** control steady-state baseline.")
        elif any(k in ql for k in ["halo", "day too", "day order"]):
            st.success("**No.** Night users do not order significantly more during the day post-launch (`3.439` vs `3.437` orders/user, DiD `p = 0.089`).")
        else:
            st.info("Try keywords like: *profit*, *city*, *free delivery*, *novelty*, *refund*, *UTC*, *duplicates*, *repeat*, *forecast*, or *day orders*.")
