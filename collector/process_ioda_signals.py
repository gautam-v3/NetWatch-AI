import json
from datetime import datetime, timezone
with open("data/iodasignals.json", "r") as file:
    data = json.load(file)

records = []

for group in data["data"]:
    for signal in group:
        simple_sources = ["bgp", "merit-nt", "ping-slash24"]
        if signal["datasource"]in simple_sources:

            values = signal["values"]
            start = signal["from"]
            step = signal["step"]

            for i in range(len(values)):

                timestamp = start + i * step

                record = {
                    "region": signal["entityName"],
                    "datasource": signal["datasource"],
                    "timestamp": timestamp,
                    "value": values[i]
                }

                records.append(record)

print("Total records:", len(records))
print(records[:3])

with open("data/ioda_processed.json", "w") as file:
    json.dump(records, file, indent=4)



with open("data/iodasignals.json", "r", encoding="utf-8") as file:
    full_response = json.load(file)

records = []
counts = {}
skipped_nulls = 0

# 2. Step through every signal dictionary
for group_list in full_response["data"]:
    for one_signal in group_list:
        entity_type = one_signal["entityType"]
        entity_code = one_signal["entityCode"]
        region = one_signal["entityName"]
        source_name = one_signal["datasource"]
        start_time = one_signal["from"]
        step_seconds = one_signal["step"]
        readings = one_signal["values"]

        counts[source_name] = 0

        # 3. Pair each reading with its timestamp
        for i in range(len(readings)):
            timestamp = start_time + i * step_seconds
            readable_time = datetime.fromtimestamp(
                timestamp, timezone.utc
            ).isoformat()
            one_reading = readings[i]

            # Skip missing readings instead of turning them into 0
            if one_reading is None:
                skipped_nulls += 1

            # Case A: simple number (merit-nt, bgp, ping-slash24)
            elif isinstance(one_reading, (int, float)):
                record = {
                    "source": "ioda",
                    "entity_type": entity_type,
                    "entity_code": entity_code,
                    "region": region,
                    "datasource": source_name,
                    "metric": "value",
                    "timestamp": timestamp,
                    "datetime": readable_time,
                    "step_seconds": step_seconds,
                    "value": one_reading
                }
                records.append(record)
                counts[source_name] += 1

            # Case B: nested list (ping-slash24-loss, ping-slash24-latency, mozilla)
            elif isinstance(one_reading, list):
                for entry in one_reading:
                    stats_dict = entry.get("agg_values", {})

                    for metric_name, metric_value in stats_dict.items():
                        record = {
                            "source": "ioda",
                            "entity_type": entity_type,
                            "entity_code": entity_code,
                            "region": region,
                            "datasource": source_name,
                            "metric": metric_name,
                            "timestamp": timestamp,
                            "datetime": readable_time,
                            "step_seconds": step_seconds,
                            "value": metric_value
                        }
                        records.append(record)
                        counts[source_name] += 1

# 4. Print a clear summary
print("Total records:", len(records))
print("Skipped None readings:", skipped_nulls)

print("\nRecords per signal:")
for name, total in counts.items():
    print(f"  {name}: {total}")

print("\nOne sample from ping-slash24-latency:")
for rec in records:
    if rec["datasource"] == "ping-slash24-latency":
        print(" ", rec)
        break

# 5. Save all 6 signals to one flat JSON file
with open("data/ioda_processed.json", "w", encoding="utf-8") as file:
    json.dump(records, file, indent=4)

print("\nSaved to data/ioda_processed.json")