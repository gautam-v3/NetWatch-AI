
import requests
import json
import time

with open("data/probes.json", "r") as file:
    probes = json.load(file)

locations = {}

url = "https://nominatim.openstreetmap.org/reverse"

headers = {
    "User-Agent": "NetWatchAI-StudentProject/1.0"
}

# Test with only 5 probes first
for probe in probes[:5]:

    coordinates = probe["geometry"]["coordinates"]

    longitude = coordinates[0]
    latitude = coordinates[1]

    params = {
        "lat": latitude,
        "lon": longitude,
        "format": "jsonv2",
        "zoom": 10
    }

    try:
        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()
        address = data.get("address", {})

        city = (
            address.get("city")
            or address.get("town")
            or address.get("village")
            or address.get("county")
            or "Unknown"
        )

        state = address.get("state", "Unknown")

        locations[probe["id"]] = {
            "latitude": latitude,
            "longitude": longitude,
            "city": city,
            "state": state
        }

        print(probe["id"], city, state)

    except (requests.exceptions.RequestException, ValueError) as e:
        print("Failed:", probe["id"], e)

    time.sleep(2)

with open("data/locations.json", "w") as file:
    json.dump(locations, file, indent=4)

print("Locations saved:", len(locations))
