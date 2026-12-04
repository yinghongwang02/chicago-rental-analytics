
import os
import json
import requests
from dotenv import load_dotenv
from pathlib import Path


# Load API key
load_dotenv()
api_key = os.getenv("RENTCAST_API_KEY")

if not api_key:
    raise ValueError("RENTCAST_API_KEY is missing")


# RentCast API endpoint
url = "https://api.rentcast.io/v1/listings/rental/long-term"

headers = {
    "Accept": "application/json",
    "X-Api-Key": api_key
}

params = {
    "city": "Chicago",
    "state": "IL",
    "status": "Active",
    "limit": 5,
    "offset": 0,
    "includeTotalCount": "true"
}


# Send API request
response = requests.get(
    url,
    headers=headers,
    params=params,
    timeout=30
)

print("Status code:", response.status_code)

response.raise_for_status()


# Read API response
data = response.json()

print("Number of returned listings:", len(data))
print("Total matching listings:",
      response.headers.get("X-Total-Count", "Unknown"))


# Inspect the first listing
if len(data) > 0:
    print("\nAvailable fields:")
    print(list(data[0].keys()))

    print("\nFirst listing summary:")

    fields = [
        "city",
        "state",
        "zipCode",
        "price",
        "bedrooms",
        "bathrooms",
        "squareFootage",
        "propertyType",
        "latitude",
        "longitude",
        "status"
    ]

    for field in fields:
        print(field, ":", data[0].get(field))


# Save the sample response locally
output_path = Path("data/raw/rentcast_sample.json")
output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4)

print("\nSample data saved to:", output_path)
