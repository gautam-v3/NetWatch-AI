import requests
import json
import time

with open("data/probes.json", "r") as file:
    probes = json.load(file)

asns = set()

for probe in probes:
    if probe["asn_v4"] is not None:
        asns.add(probe["asn_v4"])

networks = {}

url = "https://stat.ripe.net/data/as-overview/data.json"

for asn in asns:
    params = {
        "resource": "AS" + str(asn)
    }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        data = response.json()
        name = data["data"]["holder"]

        networks[asn] = name

        print(asn, name)

    except (requests.exceptions.RequestException, ValueError, KeyError) as e:
        print("Failed:", asn, e)

    time.sleep(1)

with open("data/networks.json", "w") as file:
    json.dump(networks, file, indent=4)

print("Total networks saved:", len(networks))