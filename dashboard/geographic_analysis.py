
import pandas as pd
import plotly.express as px
import streamlit as st


def build_geographic_summary(filtered_df):

    map_df = filtered_df.copy()

    # Convert geographic coordinates to numeric values.
    map_df["latitude"] = pd.to_numeric(
        map_df["latitude"], errors="coerce"
    )

    map_df["longitude"] = pd.to_numeric(
        map_df["longitude"], errors="coerce"
    )

    # Retain records with valid geographic coordinates.
    map_df = map_df.dropna(
        subset=["zip_code", "latitude", "longitude"]
    )

    map_df = map_df[
        map_df["latitude"].between(-90, 90)
        & map_df["longitude"].between(-180, 180)
    ]

    # Aggregate rental metrics by ZIP code.
    summary_df = (
        map_df.groupby("zip_code", as_index=False)
        .agg(
            latitude=("latitude", "median"),
            longitude=("longitude", "median"),
            listing_count=("rent", "size"),
            avg_rent=("rent", "mean"),
            median_rent=("rent", "median"),
            avg_rent_per_sqft=("rent_per_sqft", "mean"),
            rent_per_sqft_listing_count=(
                "rent_per_sqft", "count"
            ),
        )
    )

    summary_df["rent_per_sqft_coverage"] = (
        summary_df["rent_per_sqft_listing_count"]
        / summary_df["listing_count"]
        * 100
    )

    return summary_df


def render_geographic_analysis(filtered_df):

    st.header("Geographic Rental Market Analysis")

    st.caption(
        "Explore geographic differences in Chicago's "
        "rental housing market at the ZIP-code level."
    )

    if filtered_df.empty:
        st.info("No rental listings match the selected filters.")
        return

    col1, col2 = st.columns(2)

    with col1:
        selected_metric = st.selectbox(
            "Map Metric",
            [
                "Median Monthly Rent",
                "Average Monthly Rent",
                "Average Rent per Sqft",
            ],
            key="geographic_metric",
        )

    with col2:
        minimum_listings = st.slider(
            "Minimum Listings per ZIP Code",
            min_value=1,
            max_value=100,
            value=20,
            step=1,
            key="geographic_minimum_listings",
        )

    metric_columns = {
        "Median Monthly Rent": "median_rent",
        "Average Monthly Rent": "avg_rent",
        "Average Rent per Sqft": "avg_rent_per_sqft",
    }

    metric_column = metric_columns[selected_metric]

    summary_df = build_geographic_summary(filtered_df)

    # Apply the minimum sample requirement to records
    # that contribute to the selected metric.
    if metric_column == "avg_rent_per_sqft":

        summary_df["contributing_listings"] = (
            summary_df["rent_per_sqft_listing_count"]
        )

    else:

        summary_df["contributing_listings"] = (
            summary_df["listing_count"]
        )

    map_df = summary_df[
        summary_df["contributing_listings"]
        >= minimum_listings
    ].copy()

    map_df = map_df.dropna(subset=[metric_column])

    if map_df.empty:

        st.warning(
            "No ZIP codes meet the selected minimum "
            "listing requirement. Try lowering the threshold."
        )

        return

    fig = px.scatter_map(
        map_df,
        lat="latitude",
        lon="longitude",
        color=metric_column,
        size="contributing_listings",
        size_max=40,
        color_continuous_scale="Viridis",
        hover_name="zip_code",
        hover_data={
            "latitude": False,
            "longitude": False,
            "listing_count": True,
            "contributing_listings": True,
            "avg_rent": ":$,.2f",
            "median_rent": ":$,.2f",
            "avg_rent_per_sqft": ":$,.2f",
            "rent_per_sqft_listing_count": True,
            "rent_per_sqft_coverage": ":.2f",
        },
        labels={
            "zip_code": "ZIP Code",
            "listing_count": "Total Listings",
            "contributing_listings": "Contributing Listings",
            "avg_rent": "Average Monthly Rent",
            "median_rent": "Median Monthly Rent",
            "avg_rent_per_sqft": "Average Rent per Sqft",
            "rent_per_sqft_listing_count": "Valid Area Listings",
            "rent_per_sqft_coverage": "Area Coverage (%)",
        },
        map_style="open-street-map",
        center={
            "lat": float(map_df["latitude"].median()),
            "lon": float(map_df["longitude"].median()),
        },
        zoom=11 if len(map_df) == 1 else 9.5,
        height=600,
        opacity=0.80,
    )

    fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        coloraxis_colorbar=dict(
            title=selected_metric,
            tickprefix="$",
            tickformat=",.2f",
        ),
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="geographic_rental_map",
    )

    st.caption(
        f"Showing {len(map_df):,} of "
        f"{len(summary_df):,} ZIP codes with valid "
        f"coordinates. Minimum {minimum_listings} "
        f"contributing listings per ZIP code."
    )

    st.caption(
        "Map statistics are calculated using listings "
        "with valid geographic coordinates. "
        "Circle size represents the number of listings "
        "contributing to the selected metric. "
        "Circle color represents the selected rental metric. "
        "Locations represent median listing coordinates "
        "within each ZIP code, not individual properties "
        "or official geographic centroids."
    )
    with st.expander("View Geographic Rental Summary"):

        display_df = map_df[
            [
                "zip_code",
                "listing_count",
                "avg_rent",
                "median_rent",
                "avg_rent_per_sqft",
                "rent_per_sqft_listing_count",
                "rent_per_sqft_coverage",
            ]
        ].copy()

        display_df = display_df.sort_values(
            metric_column,
            ascending=False,
        )

        display_df = display_df.rename(
            columns={
                "zip_code": "ZIP Code",
                "listing_count": "Listings",
                "avg_rent": "Average Rent",
                "median_rent": "Median Rent",
                "avg_rent_per_sqft": "Average Rent per Sqft",
                "rent_per_sqft_listing_count": "Valid Area Listings",
                "rent_per_sqft_coverage": "Area Coverage (%)",
            }
        )

        st.dataframe(
            display_df,
            hide_index=True,
            width="stretch",
            column_config={
                "Average Rent": st.column_config.NumberColumn(
                    format="$%.2f"
                ),
                "Median Rent": st.column_config.NumberColumn(
                    format="$%.2f"
                ),
                "Average Rent per Sqft":
                    st.column_config.NumberColumn(
                        format="$%.2f"
                    ),
                "Area Coverage (%)":
                    st.column_config.NumberColumn(
                        format="%.2f%%"
                    ),
            },
        )
