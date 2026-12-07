import math

import streamlit as st
import plotly.express as px

from data_loader import (
    load_rental_listings,
    load_area_summary
)

from property_analysis import render_property_analysis
from geographic_analysis import render_geographic_analysis

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Chicago Rental Market Analytics",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Chicago Rental Market Analytics")
st.caption("Rental listing snapshot | December 3, 2026")
st.markdown("""
Explore Chicago's rental housing market through rental prices,
property characteristics, geographic patterns, and
rent-per-square-foot metrics.

Use the sidebar filters to customize your analysis.
""")


# --------------------------------------------------
# Load Data from Snowflake
# --------------------------------------------------

try:
    with st.spinner("Loading rental data from Snowflake..."):
        listings = load_rental_listings()
        area_summary = load_area_summary()

except Exception:
    st.error("Failed to load data from Snowflake. Check the connection configuration.")
    st.stop()

if listings.empty or listings["rent"].dropna().empty:
    st.warning("No rental data is available for analysis.")
    st.stop()


# --------------------------------------------------
# Sidebar Filters
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")
st.sidebar.caption("Select filters to explore the rental market.")

zip_options = sorted(
    listings["zip_code"].dropna().unique().tolist()
)

selected_zips = st.sidebar.multiselect(
    "ZIP Code",
    options=zip_options,
    default=[],
    placeholder="All ZIP codes",
    key="zip_filter"
)

property_options = sorted(
    listings["property_type"].dropna().unique().tolist()
)

selected_properties = st.sidebar.multiselect(
    "Property Type",
    options=property_options,
    default=[],
    placeholder="All property types",
    key="property_filter"
)

bedroom_options = (
    listings.sort_values("bedrooms")["bedroom_category"]
    .dropna().unique().tolist()
)

selected_bedrooms = st.sidebar.multiselect(
    "Bedrooms",
    options=bedroom_options,
    default=[],
    placeholder="All bedroom categories",
    key="bedroom_filter"
)

min_rent = math.floor(listings["rent"].min())
max_rent = math.ceil(listings["rent"].max())

if min_rent < max_rent:
    selected_rent = st.sidebar.slider(
        "Monthly Rent ($)",
        min_value=min_rent,
        max_value=max_rent,
        value=(min_rent, max_rent),
        key="rent_filter"
    )
else:
    selected_rent = (min_rent, max_rent)
    st.sidebar.caption(f"Monthly Rent: ${min_rent:,}")


def reset_filters():
    st.session_state["zip_filter"] = []
    st.session_state["property_filter"] = []
    st.session_state["bedroom_filter"] = []
    if min_rent < max_rent:
        st.session_state["rent_filter"] = (min_rent, max_rent)


st.sidebar.button(
    "Reset Filters",
    on_click=reset_filters,
    width="stretch"
)

st.sidebar.divider()
st.sidebar.caption("Data source: RentCast API | Snowflake | dbt")


# --------------------------------------------------
# Apply Filters
# --------------------------------------------------

filtered_listings = listings.copy()

if selected_zips:
    filtered_listings = filtered_listings[
        filtered_listings["zip_code"].isin(selected_zips)
    ]

if selected_properties:
    filtered_listings = filtered_listings[
        filtered_listings["property_type"].isin(selected_properties)
    ]

if selected_bedrooms:
    filtered_listings = filtered_listings[
        filtered_listings["bedroom_category"].isin(selected_bedrooms)
    ]

filtered_listings = filtered_listings[
    filtered_listings["rent"].between(
        selected_rent[0], selected_rent[1]
    )
]

if filtered_listings.empty:
    st.warning(
        "No rental listings match the selected filters. "
        "Please adjust your filter selections."
    )
    st.stop()


# --------------------------------------------------
# Market Overview and Dynamic KPI Cards
# --------------------------------------------------

st.header("Market Overview")

total_listings = len(filtered_listings)
unique_zips = filtered_listings["zip_code"].nunique()
average_rent = filtered_listings["rent"].mean()
median_rent = filtered_listings["rent"].median()
average_rent_per_sqft = filtered_listings["rent_per_sqft"].mean()
valid_sqft_count = filtered_listings["rent_per_sqft"].notna().sum()
sqft_coverage = valid_sqft_count / total_listings * 100

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Listings", f"{total_listings:,}")
col2.metric("ZIP Codes", f"{unique_zips:,}")
col3.metric("Average Monthly Rent", f"${average_rent:,.2f}")
col4.metric("Median Monthly Rent", f"${median_rent:,.2f}")

if valid_sqft_count > 0:
    col5.metric("Avg. Rent / Sqft", f"${average_rent_per_sqft:,.2f}")
else:
    col5.metric("Avg. Rent / Sqft", "N/A")

st.caption(
    f"Showing {total_listings:,} of {len(listings):,} rental listings. "
    f"Rent-per-square-foot coverage: {sqft_coverage:.2f}% "
    f"({valid_sqft_count:,} listings)."
)

st.divider()


# --------------------------------------------------
# Interactive Visualizations (Steps 52-55)
# --------------------------------------------------


st.header("Rental Comparison by ZIP Code")
st.caption("Compare asking rents across ZIP codes using the selected filters.")

metric_col, rank_col, count_col, sample_col = st.columns(4)
metric_options = {
    "Median Monthly Rent": "median_rent",
    "Average Monthly Rent": "avg_rent",
    "Average Rent per Sqft": "avg_rent_per_sqft"
}
metric_label = metric_col.selectbox("Rental Metric", list(metric_options))
ranking = rank_col.selectbox("Ranking", ["Highest", "Lowest"])
top_n = count_col.slider("Number of ZIP Codes", 5, 20, 10)
minimum_listings = sample_col.slider("Minimum Listings", 1, 100, 20)
metric_column = metric_options[metric_label]

# Reuse the dbt mart for the full snapshot; recalculate for filtered data.
if not selected_zips and not selected_properties and not selected_bedrooms and selected_rent == (min_rent, max_rent):
    zip_summary = area_summary.copy()
else:
    zip_summary = filtered_listings.groupby("zip_code", as_index=False).agg(
        listing_count=("rent", "size"),
        avg_rent=("rent", "mean"),
        median_rent=("rent", "median"),
        avg_rent_per_sqft=("rent_per_sqft", "mean"),
        rent_per_sqft_listing_count=("rent_per_sqft", "count")
    )

# Apply the sample threshold to the records contributing to the metric.
sample_column = (
    "rent_per_sqft_listing_count"
    if metric_column == "avg_rent_per_sqft" else "listing_count"
)
chart_data = zip_summary.loc[
    zip_summary[sample_column] >= minimum_listings
].dropna(subset=[metric_column]).copy()
chart_data = chart_data.sort_values(
    [metric_column, "zip_code"], ascending=[ranking == "Lowest", True]
).head(top_n)

if chart_data.empty:
    st.info("No ZIP codes meet the minimum listing threshold. Try reducing it or changing the filters.")
else:
    chart_data["zip_code"] = chart_data["zip_code"].astype(str)
    fig = px.bar(
        chart_data, x=metric_column, y="zip_code", orientation="h",
        text=metric_column,
        hover_data={"listing_count": True, "rent_per_sqft_listing_count": True,
                    metric_column: ":,.2f"},
        labels={metric_column: metric_label + " ($)", "zip_code": "ZIP Code",
                "listing_count": "Total Listings",
                "rent_per_sqft_listing_count": "Valid Rent/Sqft Listings"}
    )
    fig.update_traces(texttemplate="$%{x:,.2f}", textposition="auto", marker_color="#377eb8")
    fig.update_yaxes(type="category", categoryorder="array",
                     categoryarray=chart_data["zip_code"].tolist()[::-1])
    fig.update_xaxes(tickprefix="$")
    fig.update_layout(height=max(350, 36 * len(chart_data) + 100),
                      margin=dict(l=10, r=30, t=20, b=10), showlegend=False)
    st.plotly_chart(fig, width="stretch")
    st.caption(f"Showing {len(chart_data)} ZIP codes. Minimum {minimum_listings} contributing listings per ZIP code.")

st.divider()


# --------------------------------------------------
# Rent vs. Square Footage (Step 53)
# --------------------------------------------------

st.header("Rent vs. Square Footage")
st.caption("Explore the relationship between property size and monthly asking rent.")

color_col, range_col = st.columns(2)
scatter_color = color_col.selectbox(
    "Color By", ["Property Type", "Bedroom Category"], key="scatter_color"
)
scatter_range = range_col.selectbox(
    "Display Range", ["All Valid Listings", "Focus on Typical Listings"],
    key="scatter_range"
)

scatter_data = filtered_listings.loc[
    filtered_listings["square_footage"].between(100, 10000)
    & (filtered_listings["rent"] > 0)
    & filtered_listings["rent_per_sqft"].notna(),
    ["zip_code", "property_type", "bedroom_category", "square_footage",
     "rent", "rent_per_sqft"]
].copy()

if scatter_data.empty:
    st.info("No listings with valid square footage match the selected filters.")
else:
    scatter_data["zip_code"] = scatter_data["zip_code"].astype(str)
    scatter_data["property_type"] = scatter_data["property_type"].fillna("Unknown")
    scatter_data["bedroom_category"] = scatter_data["bedroom_category"].fillna("Unknown")
    color_column = "property_type" if scatter_color == "Property Type" else "bedroom_category"

    scatter_fig = px.scatter(
        scatter_data,
        x="square_footage",
        y="rent",
        color=color_column,
        opacity=0.55,
        render_mode="webgl",
        hover_data={"zip_code": True, "property_type": True,
                    "bedroom_category": True, "square_footage": ":,.0f",
                    "rent": ":$,.2f", "rent_per_sqft": ":$,.2f"},
        labels={"square_footage": "Square Footage (sqft)",
                "rent": "Monthly Asking Rent ($)", "zip_code": "ZIP Code",
                "property_type": "Property Type", "bedroom_category": "Bedrooms",
                "rent_per_sqft": "Rent per Sqft ($)"}
    )
    scatter_fig.update_traces(marker=dict(size=6))
    scatter_fig.update_yaxes(tickprefix="$")
    scatter_fig.update_layout(height=550, margin=dict(l=10, r=20, t=20, b=10),
                              legend_title_text=scatter_color)

    if scatter_range == "Focus on Typical Listings":
        sqft_limit = float(scatter_data["square_footage"].quantile(0.95))
        rent_limit = float(scatter_data["rent"].quantile(0.95))
        scatter_fig.update_xaxes(range=[0, sqft_limit])
        scatter_fig.update_yaxes(range=[0, rent_limit])
        st.caption("Focused view: axes are limited to the 95th percentile of each metric. "
                   "All valid records remain in the chart and KPI calculations; zoom out to see them.")

    st.plotly_chart(scatter_fig, width="stretch", key="rent_sqft_scatter")
    scatter_coverage = len(scatter_data) / len(filtered_listings) * 100
    st.caption(f"Valid area records: {len(scatter_data):,} of {len(filtered_listings):,} "
               f"filtered listings ({scatter_coverage:.2f}% coverage).")

st.divider()

# --------------------------------------------------
# Bedroom & Property Type Analysis (Step 54)
# --------------------------------------------------

render_property_analysis(filtered_listings)

st.divider()

render_geographic_analysis(filtered_listings)

# --------------------------------------------------
# Data Source and Methodology
# --------------------------------------------------

with st.expander("Data Source & Methodology"):
    st.markdown("""
    **Data Source:** RentCast Long-Term Rental Listings API

    **Snapshot Date:** December 3, 2026

    **Geographic Scope:** Listings returned for Chicago, Illinois

    **Data Pipeline:** Python → Snowflake → dbt → Streamlit

    **Data Quality and Limitations:**

    - Rental prices represent monthly asking rents, not signed lease prices.
    - Square footage outside 100–10,000 sqft is excluded from size-related calculations.
    - Bathroom counts outside 0–10 are treated as missing values.
    - Listings without valid square footage are retained for other rental market analyses.
    - Rent-per-square-foot metrics are calculated only for listings with valid square footage.
    - The dataset represents a single market snapshot rather than historical rental trends.
    - ZIP codes are used as geographic units and may not correspond exactly to neighborhoods.
    """)
