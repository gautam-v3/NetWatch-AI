import requests
import json
url = "https://atlas.ripe.net/api/v2/probes/"
params = {
    "country_code": "IN",
    "status": 1
}
response = requests.get(url, params=params, timeout=30)
x=response.raise_for_status()
print(x)
data = response.json()
print("Requested URL:", response.url)
print("Status:", response.status_code)
print("Available keys:", data.keys())
print("Total probes:", data["count"])
print(json.dumps(data["results"][0], indent=4))
all_probes = []
while url:
    response = requests.get(url, params=params,timeout=30)
    response.raise_for_status()

    data = response.json()

    all_probes.extend(data["results"])

    url = data["next"]

print("Total collected:", len(all_probes))

with open("data/probes.json", "w") as file:
    json.dump(all_probes, file, indent=4)