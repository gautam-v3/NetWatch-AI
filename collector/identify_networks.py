import json
with open("data/probes.json", "r") as file:
    probes = json.load(file)
freq = {}
for probe in probes:
    print(probe["id"], probe["asn_v4"])
    asn = probe["asn_v4"]

    if asn is not None:
        if asn in freq:
            freq[asn] += 1
        else:
            freq[asn] = 1

for asn in freq:
    print(asn, freq[asn])

print("Unique networks:", len(freq))