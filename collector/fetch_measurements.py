
import requests
import time
import json
from datetime import datetime, timezone

# 1. Load Indian probes
with open("data/probes.json", "r") as file:
    probes = json.load(file)

# 2. Load network names
with open("data/networks.json", "r") as file:
    networks = json.load(file)

# 3. Create probe IDs and ASN mapping
indian_ids = set()
probe_asn = {}

for probe in probes:
    indian_ids.add(probe["id"])
    probe_asn[probe["id"]] = probe["asn_v4"]

# 4. Convert probe IDs into a comma-separated string
probe_string = ",".join(map(str, indian_ids))

# 5. Fetch Indian measurement results
url = "https://atlas.ripe.net/api/v2/measurements/1001/results/"

end = int(time.time())
start = end - 600

params = {
    "start": start,
    "stop": end,
    "probe_ids": probe_string
}

response = requests.get(url, params=params, timeout=60)
response.raise_for_status()

data = response.json()

print("Status:", response.status_code)
print("Response time:", response.elapsed.total_seconds())
print("Total results:", len(data))

# 6. Filter Indian results for verification
indian_results = []

for record in data:
    if record["prb_id"] in indian_ids:
        indian_results.append(record)

print("Indian results:", len(indian_results))

# 7. Enrich the results
active_probes = set()
enriched_results = []

for record in indian_results:

    probe_id = record["prb_id"]
    active_probes.add(probe_id)

    asn = probe_asn.get(probe_id)
    isp = networks.get(str(asn), "Unknown")

    sent = record.get("sent")
    received = record.get("rcvd")

    # Calculate packet loss
    if sent and received is not None:
        packet_loss = ((sent - received) / sent) * 100
    else:
        packet_loss = None

    # Convert timestamp
    date = datetime.fromtimestamp(
        record["timestamp"], timezone.utc
    ).isoformat()

    enriched = {
        "measurement_id": record["msm_id"],
        "probe_id": probe_id,
        "asn": asn,
        "isp": isp,
        "latency": record.get("avg"),
        "sent": sent,
        "received": received,
        "packet_loss": packet_loss,
        "timestamp": record["timestamp"],
        "datetime": date
    }

    enriched_results.append(enriched)

# 8. Display results
print("Participating Indian probes:", len(active_probes))
print("Enriched records:", len(enriched_results))

if enriched_results:
    print(json.dumps(enriched_results[0], indent=4))

# 9. Save results
with open("data/indian_ping_results.json", "w") as file:
    json.dump(enriched_results, file, indent=4)

print("Data saved successfully")
