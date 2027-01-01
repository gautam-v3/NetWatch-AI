import json
import os
import time
from datetime import datetime, timezone
import requests

# 1. Load Indian probes (UTF-8 avoids Windows text errors)
with open("data/probes.json", "r", encoding="utf-8") as file:
    probes = json.load(file)

# 2. Load network names
with open("data/networks.json", "r", encoding="utf-8") as file:
    networks = json.load(file)

# 3. Build probe ID set and ASN lookup map
indian_ids = set()
probe_asn = {}

for probe in probes:
    probe_id = probe.get("id")
    if probe_id is not None:
        indian_ids.add(probe_id)
        probe_asn[probe_id] = probe.get("asn_v4")

# 4. Turn probe IDs into a comma-separated string
probe_string = ",".join(map(str, indian_ids))

# 5. Fetch the last 10 minutes of ping results (measurement 1001)
url = "https://atlas.ripe.net/api/v2/measurements/1001/results/"

end_time = int(time.time())
start_time = end_time - 600

params = {
    "start": start_time,
    "stop": end_time,
    "probe_ids": probe_string
}

response = requests.get(url, params=params, timeout=60)
response.raise_for_status()
raw_results = response.json()

print("Status:", response.status_code)
print("Total results:", len(raw_results))

# 6. Create folders and save a raw history copy (same idea as IODA)
os.makedirs("data/raw", exist_ok=True)
archive_path = f"data/raw/ripe_ping_1001_{end_time}.json"
with open(archive_path, "w", encoding="utf-8") as file:
    json.dump(raw_results, file)

# 7. Keep only valid Indian rows and enrich them
active_probes = set()
enriched_results = []
cleaned_latency_count = 0

for record in raw_results:
    probe_id = record.get("prb_id")
    timestamp = record.get("timestamp")

    # Skip broken or non-Indian rows
    if probe_id not in indian_ids or timestamp is None:
        continue

    active_probes.add(probe_id)

    asn = probe_asn.get(probe_id)
    isp = networks.get(str(asn), "Unknown")

    sent = record.get("sent")
    received = record.get("rcvd")

    # Calculate packet loss safely
    if sent and received is not None:
        packet_loss = ((sent - received) / sent) * 100
    else:
        packet_loss = None

    # Turn impossible negative latency (-1 = failed ping) into None
    latency = record.get("avg")
    if latency is not None and latency < 0:
        latency = None
        cleaned_latency_count += 1

    readable_time = datetime.fromtimestamp(timestamp, timezone.utc).isoformat()

    enriched = {
        "measurement_id": record.get("msm_id"),
        "probe_id": probe_id,
        "asn": asn,
        "isp": isp,
        "latency": latency,
        "sent": sent,
        "received": received,
        "packet_loss": packet_loss,
        "timestamp": timestamp,
        "datetime": readable_time
    }
    enriched_results.append(enriched)

# 8. Show a quick summary
print("Participating Indian probes:", len(active_probes))
print("Enriched records:", len(enriched_results))
print("Cleaned negative latencies:", cleaned_latency_count)

if len(enriched_results) > 0:
    print(json.dumps(enriched_results[0], indent=4))

# 9. Save enriched results
with open("data/indian_ping_results.json", "w", encoding="utf-8") as file:
    json.dump(enriched_results, file, indent=4)

print("Saved history copy:", archive_path)
print("Saved enriched copy: data/indian_ping_results.json")