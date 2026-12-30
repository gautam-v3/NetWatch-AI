import requests
import time
import json

url = "https://api.ioda.inetintel.cc.gatech.edu/v2/signals/raw/region/1776"

end = int(time.time())
start = end - 86400

params = {
    "from": start,
    "until": end
}

response = requests.get(url, params=params, timeout=60)

print("URL:", response.url)
print("Status:", response.status_code)

response.raise_for_status()

data = response.json()

with open("data/iodasignals.json", "w") as file:
    json.dump(data, file, indent=4)

print("IODA data saved successfully")