
import requests
import time
import json
import os

# IODA API endpoint
url = "https://api.ioda.inetintel.cc.gatech.edu/v2/signals/raw/region/1776"

# Retrieve the previous 24 hours
end = int(time.time())
start = end - 86400

params = {
    "from": start,
    "until": end
}

# Make API request
response = requests.get(
    url,
    params=params,
    timeout=60
)

response.raise_for_status()

# Convert response into Python data
data = response.json()

# Display basic information
print("API Status:", response.status_code)
print("Data type:", type(data))

print("\nTop-level keys:")
print(data.keys() if isinstance(data, dict) else "Not a dictionary")

# Display a small sample
print("\nSample response:")
print(json.dumps(data, indent=2)[:5000])

# Save original response
os.makedirs("data/raw", exist_ok=True)

with open(
    "data/raw/ioda_region_1776.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(data, file, indent=2)

print("\nRaw data saved successfully!")
