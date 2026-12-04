
import os
import json
import time
import requests

from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("RENTCAST_API_KEY")

URL = "https://api.rentcast.io/v1/listings/rental/long-term"

PAGE_SIZE = 500
MAX_REQUESTS = 22


def extract_listings():

    if not API_KEY:
        raise ValueError("RENTCAST_API_KEY is missing")

    headers = {
        "Accept": "application/json",
        "X-Api-Key": API_KEY
    }

    all_listings = []
    offset = 0
    request_count = 0
    total_count = None
    extraction_complete = False

    extracted_at = datetime.now(timezone.utc).isoformat()

    while request_count < MAX_REQUESTS:

        params = {
            "city": "Chicago",
            "state": "IL",
            "status": "Active",
            "limit": PAGE_SIZE,
            "offset": offset,
            "includeTotalCount": "true"
        }

        print(
            f"Request {request_count + 1}: "
            f"offset={offset}"
        )

        request_count += 1

        try:
            response = requests.get(
                URL,
                headers=headers,
                params=params,
                timeout=60
            )

            response.raise_for_status()
            listings = response.json()

        except (requests.RequestException, ValueError) as error:
            print("API request failed:", error)
            break

        if not isinstance(listings, list):
            print("Unexpected API response format")
            break

        # Get total number of matching listings
        if total_count is None:
            total_header = response.headers.get("X-Total-Count")

            if total_header and total_header.isdigit():
                total_count = int(total_header)
                print("Total matching listings:", total_count)

        # Add current page to the raw dataset
        all_listings.extend(listings)

        print("Records returned:", len(listings))
        print("Total collected:", len(all_listings))
        print("-" * 40)

        # Stop when the final page is reached
        if len(listings) < PAGE_SIZE:
            extraction_complete = True
            break

        offset += len(listings)

        # Avoid sending requests too quickly
        time.sleep(1)

    metadata = {
        "source": "RentCast Rental Listings API",
        "endpoint": URL,
        "city": "Chicago",
        "state": "IL",
        "status": "Active",
        "extracted_at_utc": extracted_at,
        "expected_total": total_count,
        "records_collected": len(all_listings),
        "api_requests": request_count,
        "extraction_complete": extraction_complete
    }

    return all_listings, metadata


def save_data(listings, metadata):

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    if metadata["extraction_complete"]:
        data_path = RAW_DIR / "chicago_rental_listings.json"
        metadata_path = RAW_DIR / "extraction_metadata.json"
    else:
        data_path = RAW_DIR / "chicago_rental_listings_partial.json"
        metadata_path = RAW_DIR / "extraction_metadata_partial.json"

    with open(data_path, "w", encoding="utf-8") as file:
        json.dump(listings, file, indent=2)

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=2)

    print("\nData saved to:", data_path)
    print("Metadata saved to:", metadata_path)


def main():

    print("Starting Chicago rental data extraction...\n")

    listings, metadata = extract_listings()

    save_data(listings, metadata)

    print("\nExtraction Summary")
    print("=" * 40)

    for key, value in metadata.items():
        print(f"{key}: {value}")

    if not metadata["extraction_complete"]:
        print("\nWARNING: Extraction is incomplete.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
