
import json
import pandas as pd

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "chicago_rental_listings.json"
)


def main():

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    df = pd.DataFrame(data)

    print("\n1. Dataset Overview")
    print("=" * 50)

    print("Total records:", len(df))
    print("Total columns:", len(df.columns))
    print("Unique listing IDs:", df["id"].nunique())
    print("Duplicate listing IDs:", df["id"].duplicated().sum())

    print("\n2. Geographic Coverage")
    print("=" * 50)

    print("Cities:")
    print(df["city"].value_counts(dropna=False))

    print("\nStates:")
    print(df["state"].value_counts(dropna=False))

    print("\nListing status:")
    print(df["status"].value_counts(dropna=False))

    print("\nUnique ZIP codes:", df["zipCode"].nunique())

    print("\nTop 15 ZIP codes:")
    print(df["zipCode"].value_counts().head(15))

    print("\n3. Missing Values")
    print("=" * 50)

    important_columns = [
        "id",
        "price",
        "bedrooms",
        "bathrooms",
        "squareFootage",
        "propertyType",
        "zipCode",
        "latitude",
        "longitude",
        "yearBuilt",
        "daysOnMarket"
    ]

    missing_count = df[important_columns].isna().sum()

    missing_percentage = (
        df[important_columns].isna().mean() * 100
    ).round(2)

    missing_summary = pd.DataFrame({
        "missing_count": missing_count,
        "missing_percentage": missing_percentage
    })

    print(missing_summary)

    print("\n4. Numerical Statistics")
    print("=" * 50)

    numeric_columns = [
        "price",
        "bedrooms",
        "bathrooms",
        "squareFootage",
        "daysOnMarket"
    ]

    numeric_data = df[numeric_columns].apply(
        pd.to_numeric,
        errors="coerce"
    )

    print(numeric_data.describe().round(2).to_string())

    print("\n5. Property Type Distribution")
    print("=" * 50)

    print(df["propertyType"].value_counts(dropna=False))

    print("\n6. Bedroom Distribution")
    print("=" * 50)

    print(
        df["bedrooms"]
        .value_counts(dropna=False)
        .sort_index()
    )

    print("\n7. Data Quality Checks")
    print("=" * 50)

    price = numeric_data["price"]
    sqft = numeric_data["squareFootage"]

    print("Missing or invalid rent:", price.isna().sum())
    print("Non-positive rent:", (price <= 0).sum())

    print("Missing or invalid sqft:", sqft.isna().sum())
    print("Non-positive sqft:", (sqft <= 0).sum())

    valid_coordinates = (
        df["latitude"].notna()
        & df["longitude"].notna()
    )

    print("Listings with coordinates:", valid_coordinates.sum())

    valid_rent_sqft = (price > 0) & (sqft > 0)

    print(
        "Listings usable for rent per sqft:",
        valid_rent_sqft.sum()
    )

    print(
        "Rent per sqft coverage:",
        round(valid_rent_sqft.mean() * 100, 2),
        "%"
    )

    print("\nData inspection completed.")


if __name__ == "__main__":
    main()
