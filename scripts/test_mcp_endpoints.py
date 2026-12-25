
import json
import requests
from pathlib import Path

INPUT_FILE = Path("data/registry_metadata.json")
OUTPUT_FILE = Path("data/endpoint_test_results.json")

def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        servers = json.load(file)

    results = []

    # Sirf pehle 10 servers test honge
    for server in servers[:10]:
        name = server.get("name")
        remotes = server.get("remotes", [])

        if not remotes:
            results.append({
                "name": name,
                "status": "NO_ENDPOINT",
                "message": "No remote endpoint found"
            })
            continue

        for remote in remotes:
            url = remote.get("url")

            try:
                response = requests.get(
                    url,
                    timeout=10,
                    headers={"Accept": "application/json, text/event-stream"}
                )

                results.append({
                    "name": name,
                    "url": url,
                    "http_status": response.status_code,
                    "status": "REACHABLE" if response.status_code < 500 else "SERVER_ERROR"
                })

            except requests.RequestException as error:
                results.append({
                    "name": name,
                    "url": url,
                    "status": "UNREACHABLE",
                    "message": str(error)
                })

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("Endpoint testing completed!")
    print(f"Results: {len(results)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
