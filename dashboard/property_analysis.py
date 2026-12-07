
import pandas as pd
import plotly.express as px
import streamlit as st


BEDROOM_ORDER = [
    "Studio",
    "1 Bedroom",
    "2 Bedrooms",
    "3 Bedrooms",
    "4+ Bedrooms",
    "Unknown"
]


def render_property_analysis(filtered_df):

    st.header("Rental Distribution by Property Characteristics")

    st.caption(
        "Compare rental price distributions across bedroom "
        "categories and property types."
    )

    # Interactive controls
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        group_option = st.selectbox(
            "Group By",
            ["Bedroom Category", "Property Type"],
            key="property_group"
        )

    with col2:
        metric_option = st.selectbox(
            "Rental Metric",
            ["Monthly Rent", "Rent per Sqft"],
            key="property_metric"
        )

    with col3:
        minimum_listings = st.slider(
            "Minimum Listings",
            min_value=1,
            max_value=100,
            value=20,
            step=1,
            key="property_minimum_listings"
        )

    with col4:
        show_outliers = st.checkbox(
            "Show Outliers",
            value=False,
            key="property_show_outliers"
        )

    # Map display options to dataframe columns
    group_mapping = {
        "Bedroom Category": "bedroom_category",
        "Property Type": "property_type"
    }

    metric_mapping = {
        "Monthly Rent": "rent",
        "Rent per Sqft": "rent_per_sqft"
    }

    group_column = group_mapping[group_option]
    metric_column = metric_mapping[metric_option]

    # Prepare valid records
    plot_df = filtered_df[
        [group_column, metric_column]
    ].copy()

    plot_df[metric_column] = pd.to_numeric(
        plot_df[metric_column],
        errors="coerce"
    )

    plot_df = plot_df.dropna(
        subset=[group_column, metric_column]
    )

    plot_df = plot_df[
        plot_df[metric_column] > 0
    ]

    valid_record_count = len(plot_df)

    # Apply minimum sample size requirement
    group_counts = plot_df.groupby(
        group_column
    )[metric_column].count()

    eligible_groups = group_counts[
        group_counts >= minimum_listings
    ].index

    plot_df = plot_df[
        plot_df[group_column].isin(eligible_groups)
    ]

    if plot_df.empty:
        st.warning(
            "No groups meet the current filter and minimum "
            "listing requirements. Try adjusting the filters."
        )
        return

    # Determine category order
    if group_column == "bedroom_category":

        category_order = [
            category
            for category in BEDROOM_ORDER
            if category in plot_df[group_column].unique()
        ]

        additional_categories = [
            category
            for category in plot_df[group_column].unique()
            if category not in category_order
        ]

        category_order += additional_categories

    else:

        category_order = (
            plot_df.groupby(group_column)[metric_column]
            .median()
            .sort_values()
            .index
            .tolist()
        )

    # Axis label
    if metric_column == "rent":
        metric_label = "Monthly Asking Rent ($)"
    else:
        metric_label = "Monthly Rent per Sqft ($)"

    # Interactive box plot
    fig = px.box(
        plot_df,
        x=group_column,
        y=metric_column,
        color=group_column,
        points="outliers" if show_outliers else False,
        category_orders={
            group_column: category_order
        },
        labels={
            group_column: group_option,
            metric_column: metric_label
        },
        color_discrete_sequence=px.colors.qualitative.Safe
    )

    fig.update_traces(
        quartilemethod="linear"
    )

    fig.update_layout(
        height=500,
        showlegend=False,
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis_title=group_option,
        yaxis_title=metric_label,
        yaxis_tickprefix="$",
        yaxis_tickformat=",.0f"
        if metric_column == "rent"
        else ",.2f"
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="property_distribution_chart"
    )

    st.caption(
        f"Showing {len(plot_df):,} listings across "
        f"{len(eligible_groups):,} groups. "
        f"{valid_record_count:,} of {len(filtered_df):,} "
        "filtered listings have valid values for the selected "
        "metric before the minimum listing requirement."
    )

    if not show_outliers:
        st.caption(
            "Individual outlier markers are hidden for readability. "
            "All eligible records remain in the statistical calculations."
        )

    # Statistical summary
    summary = (
        plot_df.groupby(group_column)[metric_column]
        .agg(
            listing_count="count",
            average="mean",
            median="median",
            q1=lambda x: x.quantile(0.25),
            q3=lambda x: x.quantile(0.75)
        )
        .reindex(category_order)
        .reset_index()
    )

    summary = summary.rename(
        columns={
            group_column: group_option,
            "listing_count": "Listings",
            "average": "Average",
            "median": "Median",
            "q1": "25th Percentile",
            "q3": "75th Percentile"
        }
    )

    with st.expander(
        "View Rental Distribution Summary",
        expanded=False
    ):

        st.dataframe(
            summary,
            hide_index=True,
            width="stretch",
            column_config={
                "Listings": st.column_config.NumberColumn(
                    format="%d"
                ),
                "Average": st.column_config.NumberColumn(
                    format="$%.2f"
                ),
                "Median": st.column_config.NumberColumn(
                    format="$%.2f"
                ),
                "25th Percentile": st.column_config.NumberColumn(
                    format="$%.2f"
                ),
                "75th Percentile": st.column_config.NumberColumn(
                    format="$%.2f"
                )
            }
        )

    with st.expander("How to Interpret This Chart"):

        st.markdown(
            """
            - **Median:** The middle rental price within each group.
            - **Box:** The middle 50% of rental observations,
              between the 25th and 75th percentiles.
            - **Whiskers:** The range of observations within
              1.5 times the interquartile range.
            - **Outliers:** Observations beyond the whiskers.
            - **Minimum listings:** Groups with insufficient valid
              observations are excluded from the visualization.

            Rental differences may also reflect location, property
            size, amenities, and other market characteristics.
            The chart describes asking rents rather than signed
            lease prices.
            """
        )
