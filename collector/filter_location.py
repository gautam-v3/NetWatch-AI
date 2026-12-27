import json
import math

with open("data/probes.json", "r") as file:
    probes = json.load(file)

with open("data/networks.json", "r") as file:
    networks = json.load(file)


# Calculate geographical distance in km
def distance(lat1, lon1, lat2, lon2):

    R = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2)**2 + \
        math.cos(lat1) * math.cos(lat2) * \
        math.sin(dlon / 2)**2

    c = 2 * math.asin(math.sqrt(min(1, a)))

    return R * c


# Chennai coordinates
user_lat = 13.0827
user_lon = 80.2707

radius = 50

count = 0


isp_count = {}

for probe in probes:

    coordinates = probe["geometry"]["coordinates"]

    lon = coordinates[0]
    lat = coordinates[1]

    km = distance(user_lat, user_lon, lat, lon)

    if km <= radius:

        asn = probe["asn_v4"]
        isp = networks.get(str(asn), "Unknown")

        if isp in isp_count:
            isp_count[isp] += 1
        else:
            isp_count[isp] = 1

        print(probe["id"], isp, round(km, 2), "km")

        count += 1

print("Total nearby probes:", count)

print("\nISP coverage:")

for isp, count in isp_count.items():
    print(isp, ":", count)
