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
page_number = 1

# Keep looping as long as there is a next page link
while url is not None:
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    # Print total count only on the first page
    if page_number == 1:
        print(f"Expected total probes:", data.get("count"))

    # Add this page's probes into our big list
    page_results = data.get("results", [])
    all_probes.extend(page_results)
    print(f"Page {page_number}: got {len(page_results)} probes")

    # Move to the next page link, and turn off params
    url = data.get("next")
    params = None
    page_number += 1

print(f"Total collected:", len(all_probes))

with open("data/probes.json", "w") as file:
    json.dump(all_probes, file, indent=4)