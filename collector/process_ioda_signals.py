import json

with open("data/iodasignals.json", "r") as file:
    data = json.load(file)

records = []

for group in data["data"]:
    for signal in group:

        if signal["datasource"] == "bgp":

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