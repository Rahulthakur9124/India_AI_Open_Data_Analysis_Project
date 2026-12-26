from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


DATA_DIR = Path(__file__).parent / "powerbi_data"
LAUNCH_DATE = date(2026, 9, 28)
STORE_NIGHT_COST = 2300

st.set_page_config(
    page_title="Zippto | Night Owl",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background: #f5f7fb; color: #17243b; }
    [data-testid="stHeader"] { background: rgba(245,247,251,.9); }
    [data-testid="stSidebar"] { background: #101d35; }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { color: #eef4ff; }
    [data-testid="stSidebar"] [data-baseweb="select"] input,
    [data-testid="stSidebar"] [data-baseweb="input"] input { color: #17243b !important; }
    [data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #17243b; }
    [data-testid="stSidebar"] button {
        color: #17243b !important; background: #eef2f8 !important;
        border: 1px solid #d5deeb !important;
    }
    [data-testid="stSidebar"] button p { color: #17243b !important; }
    [data-testid="stSidebar"] button:hover {
        color: #fff !important; background: #7656d6 !important;
        border-color: #7656d6 !important;
    }
    [data-testid="stSidebar"] button:hover p { color: #fff !important; }
    [data-testid="stMetric"] {
        background: #fff; border: 1px solid #e6ebf2; border-radius: 14px;
        min-height: 112px; padding: 16px 18px;
        box-shadow: 0 3px 14px rgba(27,45,75,.04);
    }
    [data-testid="stMetricLabel"] { color: #6b7890; }
    [data-testid="stMetricValue"] { font-size: clamp(1.3rem, 2vw, 2rem); }
    h1, h2, h3 { color: #17243b; }
    .eyebrow { color: #687994; font-size: .85rem; letter-spacing: .08em; text-transform: uppercase; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading cleaned project data…")
def load_table(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / name)


@st.cache_data(show_spinner="Preparing order data…")
def load_orders() -> pd.DataFrame:
    data = pd.read_csv(DATA_DIR / "FactDeliveredOrders.csv", parse_dates=["order_date"])
    data = data.loc[data["since_launch"].astype(str).str.lower().eq("true")].copy()
    data["net_gmv"] = data["gmv"] + data["refund_gmv"]
    return data


def money(value: float) -> str:
    if pd.isna(value):
        return "—"
    return f"₹{value:,.0f}"


def percentage(value: float) -> str:
    return f"{value:.1f}%"


def period_nights(start: date, end: date) -> int:
    first_costed_night = max(start, LAUNCH_DATE)
    return max(0, (end - first_costed_night).days + 1)


def store_counts() -> pd.Series:
    stores = load_table("DimStores.csv")
    enabled = stores["night_enabled"].astype(str).str.lower().eq("true")
    return stores.loc[enabled].groupby("city_clean")["store_id"].nunique()


orders = load_orders()
if orders.empty:
    st.error("No post-launch delivered orders were found in powerbi_data/FactDeliveredOrders.csv.")
    st.stop()

min_date = max(orders["order_date"].min().date(), LAUNCH_DATE)
max_date = orders["order_date"].max().date()
city_options = sorted(orders["city"].dropna().unique().tolist())

with st.sidebar:
    st.markdown("## 🦉 Zippto")
    st.caption("NIGHT OWL · BUSINESS PERFORMANCE")
    page = st.radio(
        "Dashboard",
        [
            "Executive overview",
            "Night vs day",
            "City economics",
            "Free-delivery experiment",
            "Order explorer",
            "Data quality & answers",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    date_window = st.selectbox(
        "Date window",
        ["Full launch period", "Last 28 days", "Last 14 days", "Custom range"],
    )
    if date_window == "Custom range":
        selected_dates = st.date_input(
            "Launch-period dates",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
        if isinstance(selected_dates, tuple):
            start_date = (
                selected_dates[0]
                if selected_dates and selected_dates[0]
                else min_date
            )
            end_date = (
                selected_dates[1]
                if len(selected_dates) > 1 and selected_dates[1]
                else start_date
            )
        else:
            start_date = end_date = selected_dates
    elif date_window == "Full launch period":
        start_date, end_date = min_date, max_date
    else:
        window_days = 28 if date_window == "Last 28 days" else 14
        start_date = max(min_date, max_date - timedelta(days=window_days - 1))
        end_date = max_date

    st.session_state.setdefault("city_filter", city_options)
    city_actions = st.columns(2)
    if city_actions[0].button("All cities", key="select_all_cities"):
        st.session_state["city_filter"] = city_options
    if city_actions[1].button("Clear", key="clear_cities"):
        st.session_state["city_filter"] = []
    selected_cities = st.multiselect(
        "City", city_options, key="city_filter", help="Choose one or more cities."
    )

    st.session_state.setdefault("time_band_filter", ["Night", "Day"])
    band_actions = st.columns(2)
    if band_actions[0].button("Both bands", key="select_both_bands"):
        st.session_state["time_band_filter"] = ["Night", "Day"]
    if band_actions[1].button("Clear", key="clear_bands"):
        st.session_state["time_band_filter"] = []
    selected_bands = st.multiselect(
        "Time band",
        ["Night", "Day"],
        key="time_band_filter",
        help="Night is 00:00–03:59 IST; Day is 04:00–23:59 IST.",
    )
    st.caption(
        f"Showing {start_date:%d %b} – {end_date:%d %b %Y}. "
        "Order views use delivered orders since launch."
    )

date_mask = orders["order_date"].dt.date.between(start_date, end_date)
filtered = orders.loc[
    date_mask
    & orders["city"].isin(selected_cities)
    & orders["time_band"].isin(selected_bands)
].copy()

st.markdown('<div class="eyebrow">Zippto · India AI Open Round 2</div>', unsafe_allow_html=True)
st.title(page)
st.caption(
    f"Filtered to {start_date:%d %b %Y} – {end_date:%d %b %Y} · "
    f"{len(selected_cities)} cities · {', '.join(selected_bands) or 'no time bands selected'}"
)

if filtered.empty and page in {
    "Executive overview",
    "Night vs day",
    "City economics",
    "Order explorer",
}:
    st.info("No delivered orders match the selected filters. Adjust the sidebar filters.")
    st.stop()

night_orders = filtered.loc[filtered["time_band"].eq("Night")]
day_orders = filtered.loc[filtered["time_band"].eq("Day")]
enabled_stores = store_counts()
night_cost = period_nights(start_date, end_date) * STORE_NIGHT_COST * int(
    enabled_stores.reindex(selected_cities).fillna(0).sum()
)
night_cm_per_order = (
    (night_orders["contribution_before_store"].sum() - night_cost) / len(night_orders)
    if not night_orders.empty
    else float("nan")
)


def render_order_metrics() -> None:
    night_share = len(night_orders) / len(filtered) if len(filtered) else 0
    on_time_rate = filtered["on_time"].astype(str).str.lower().eq("true").mean()
    aov = filtered["gmv"].sum() / len(filtered)
    repeat_customers = (
        night_orders.groupby("customer_id").size().ge(2).sum()
        / night_orders["customer_id"].nunique()
        if not night_orders.empty
        else 0
    )
    first_row = st.columns(3)
    first_row[0].metric("Delivered orders", f"{len(filtered):,}")
    first_row[1].metric("Net GMV", money(filtered["net_gmv"].sum()))
    first_row[2].metric("Night order share", percentage(night_share * 100))
    second_row = st.columns(3)
    second_row[0].metric("Night CM / order", money(night_cm_per_order))
    second_row[1].metric("Night repeat rate", percentage(repeat_customers * 100))
    second_row[2].metric("On-time delivery", percentage(on_time_rate * 100))
    st.caption(
        f"Filtered AOV: {money(aov)} · "
        f"Night store costs include enabled-store nights with zero orders ({money(night_cost)} "
        f"for this selection)."
    )


def render_overview() -> None:
    render_order_metrics()
    st.subheader("Order and GMV trends")
    weekly = filtered.assign(
        week_start=filtered["order_date"].dt.to_period("W-SUN").dt.start_time
    ).groupby(["week_start", "time_band"], as_index=False).agg(
        orders=("order_id", "count"), net_gmv=("net_gmv", "sum")
    )
    left, right = st.columns(2)
    with left:
        fig = px.line(
            weekly,
            x="week_start",
            y="orders",
            color="time_band",
            markers=True,
            labels={"week_start": "Week", "orders": "Delivered orders", "time_band": "Time"},
            color_discrete_map={"Night": "#7656d6", "Day": "#19a6a0"},
        )
        st.plotly_chart(fig, width="stretch")
    with right:
        city_gmv = filtered.groupby("city", as_index=False)["net_gmv"].sum().sort_values(
            "net_gmv", ascending=True
        )
        fig = px.bar(
            city_gmv,
            x="net_gmv",
            y="city",
            orientation="h",
            labels={"net_gmv": "Net GMV (₹)", "city": "City"},
            color="net_gmv",
            color_continuous_scale=["#c7d7f0", "#4468aa"],
        )
        st.plotly_chart(fig, width="stretch")
    st.info(
        "Net GMV is delivered GMV plus linked negative refund GMV. "
        "Night contribution margin subtracts ₹2,300 per enabled store for every "
        "calendar night in the selected launch-period range."
    )


def render_night_day() -> None:
    render_order_metrics()
    st.subheader("Operating performance by time band")
    summaries = []
    for band, group in filtered.groupby("time_band"):
        summaries.append(
            {
                "Time band": band,
                "Orders": len(group),
                "AOV (₹)": group["gmv"].mean(),
                "On-time (%)": group["on_time"].astype(str).str.lower().eq("true").mean() * 100,
                "Refunded GMV (%)": group["refund_gmv"].abs().sum()
                / group["gmv"].sum()
                * 100,
                "Contribution before store cost / order (₹)": group[
                    "contribution_before_store"
                ].mean(),
            }
        )
    summary = pd.DataFrame(summaries)
    if not summary.empty:
        left, right = st.columns(2)
        with left:
            fig = px.bar(
                summary,
                x="Time band",
                y=["AOV (₹)", "Contribution before store cost / order (₹)"],
                barmode="group",
                labels={"value": "₹ per order", "variable": "Metric"},
                color_discrete_sequence=["#19a6a0", "#7656d6"],
            )
            st.plotly_chart(fig, width="stretch")
        with right:
            fig = px.bar(
                summary,
                x="Time band",
                y=["On-time (%)", "Refunded GMV (%)"],
                barmode="group",
                labels={"value": "Percent", "variable": "Metric"},
                color_discrete_sequence=["#19a6a0", "#e7a74e"],
            )
            st.plotly_chart(fig, width="stretch")
        st.dataframe(summary.round(2), width="stretch", hide_index=True)
    st.caption(
        "Night contribution margin per order is shown in the KPI row after subtracting "
        "all selected cities' night-enabled store costs."
    )


def render_city_economics() -> None:
    render_order_metrics()
    st.subheader("Selected-city economics")
    rows = []
    for city, group in filtered.groupby("city"):
        city_night = group.loc[group["time_band"].eq("Night")]
        city_cost = (
            period_nights(start_date, end_date)
            * STORE_NIGHT_COST
            * int(enabled_stores.get(city, 0))
        )
        rows.append(
            {
                "City": city,
                "Orders": len(group),
                "Net GMV (₹)": group["net_gmv"].sum(),
                "Night orders": len(city_night),
                "Night store cost (₹)": city_cost,
                "Night CM / order (₹)": (
                    (city_night["contribution_before_store"].sum() - city_cost)
                    / len(city_night)
                    if not city_night.empty
                    else float("nan")
                ),
            }
        )
    city_summary = pd.DataFrame(rows).sort_values("Net GMV (₹)", ascending=False)
    left, right = st.columns(2)
    with left:
        fig = px.bar(
            city_summary,
            x="City",
            y="Net GMV (₹)",
            color="Net GMV (₹)",
            color_continuous_scale=["#c7d7f0", "#4468aa"],
        )
        st.plotly_chart(fig, width="stretch")
    with right:
        fig = px.bar(
            city_summary,
            x="City",
            y="Night CM / order (₹)",
            color="Night CM / order (₹)",
            color_continuous_scale=["#cf6470", "#e5b34d", "#19a6a0"],
            color_continuous_midpoint=0,
        )
        st.plotly_chart(fig, width="stretch")
    st.dataframe(city_summary.round(2), width="stretch", hide_index=True)


def render_experiment() -> None:
    st.subheader("Free delivery and night-order lift")
    st.caption(
        "Experiment results use all assigned customers, including zero-order users. "
        "City and time-band filters do not apply to the randomized experiment."
    )
    experiment = load_table("ExperimentWeekly.csv")
    experiment["week_start"] = pd.to_datetime(experiment["week_start"])
    experiment = experiment.loc[
        experiment["week_start"].dt.date.between(start_date, end_date)
    ]
    assignment = load_table("ExperimentAssignment.csv")
    assigned = assignment.groupby("experiment_group")["customer_id"].nunique()
    all_weeks = load_table("ExperimentWeekly.csv")
    control_rate = all_weeks["control"].sum() / assigned["control"]
    free_rate = all_weeks["free_delivery"].sum() / assigned["free_delivery"]
    lift = (free_rate / control_rate - 1) * 100
    st.metric("Overall experiment lift", f"+{lift:.2f}%")
    st.caption(
        "Lift is based on total night orders divided by assigned users in each group; "
        "the denominator includes zero-order users."
    )
    if experiment.empty:
        st.info("No experiment weeks fall within the selected date range.")
        return
    trend = experiment.melt(
        id_vars="week_start",
        value_vars=["control_per_user", "free_per_user"],
        var_name="group",
        value_name="night_orders_per_user",
    )
    trend["group"] = trend["group"].map(
        {"control_per_user": "Control", "free_per_user": "Free delivery"}
    )
    left, right = st.columns([2, 1])
    with left:
        fig = px.line(
            trend,
            x="week_start",
            y="night_orders_per_user",
            color="group",
            markers=True,
            labels={
                "week_start": "Week",
                "night_orders_per_user": "Night orders / assigned user",
                "group": "Experiment group",
            },
            color_discrete_map={"Control": "#687994", "Free delivery": "#7656d6"},
        )
        st.plotly_chart(fig, width="stretch")
    with right:
        fig = px.bar(
            experiment,
            x="week_start",
            y="lift_pct",
            labels={"week_start": "Week", "lift_pct": "Lift (%)"},
            color="lift_pct",
            color_continuous_scale=["#d9e2f2", "#7656d6"],
        )
        st.plotly_chart(fig, width="stretch")
    st.dataframe(experiment, width="stretch", hide_index=True)


def render_order_explorer() -> None:
    st.subheader("Filtered delivered-order records")
    st.caption(
        "Showing the latest 500 matching rows. The download contains all matching rows."
    )
    display = filtered.sort_values("order_date", ascending=False).head(500)
    st.dataframe(display, width="stretch", hide_index=True)
    st.download_button(
        "Download all filtered orders (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="zippto_filtered_delivered_orders.csv",
        mime="text/csv",
    )


def render_quality_and_answers() -> None:
    st.subheader("Data quality checks")
    quality = load_table("DataQualitySummary.csv")
    st.dataframe(quality, width="stretch", hide_index=True)
    st.subheader("Business question answer table")
    answers = load_table("AnswerTable.csv")
    st.dataframe(answers, width="stretch", hide_index=True)
    st.warning(
        "Margin and refund assumptions should be validated with Finance before "
        "using these results for operational decisions."
    )
    with st.expander("Methodology and assumptions"):
        st.markdown(
            """
            - All order views use cleaned delivered orders since launch.
            - Night is 00:00–03:59 IST; Day is 04:00–23:59 IST.
            - Refund GMV is linked to the delivered order and is negative in net GMV.
            - Night store costs are ₹2,300 per enabled store per calendar night,
              including nights with zero orders.
            - Experiment denominators include every assigned customer, including
              users with no night orders; the experiment is not segmented by city.
            """
        )


if page == "Executive overview":
    render_overview()
elif page == "Night vs day":
    render_night_day()
elif page == "City economics":
    render_city_economics()
elif page == "Free-delivery experiment":
    render_experiment()
elif page == "Order explorer":
    render_order_explorer()
else:
    render_quality_and_answers()
