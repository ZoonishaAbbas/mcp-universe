import json
import time
from pathlib import Path

import requests

API_URL = "https://registry.modelcontextprotocol.io/v0.1/servers"
OUTPUT_FILE = Path("data/registry_servers.json")

MAX_NEW_SERVERS = 5000
RETRIES = 3


def save_servers(servers):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            list(servers.values()),
            file,
            indent=4,
            ensure_ascii=False
        )


def collect_servers():
    servers = {}
    # Refresh records by name while retaining entries absent from the latest
    # registry response. Collection is additive and does not prune local data.
    if OUTPUT_FILE.exists():
        try:
            with OUTPUT_FILE.open("r", encoding="utf-8") as file:
                for item in json.load(file):
                    server = item.get("server", item)
                    name = server.get("name")
                    if name:
                        servers[name.lower()] = item
        except (OSError, json.JSONDecodeError):
            print("Existing registry file could not be loaded; preserving it and stopping.")
            return
    cursor = None
    new_servers = 0

    try:
        while new_servers < MAX_NEW_SERVERS:

            params = {"limit": 100}

            if cursor:
                params["cursor"] = cursor

            # Retry failed requests
            for attempt in range(1, RETRIES + 1):
                try:
                    response = requests.get(
                        API_URL,
                        params=params,
                        timeout=30
                    )

                    response.raise_for_status()
                    data = response.json()

                    break

                except requests.RequestException as error:
                    print(
                        f"Request failed "
                        f"(attempt {attempt}/{RETRIES}): {error}"
                    )

                    if attempt == RETRIES:
                        print("Skipping this page.")
                        return

                    time.sleep(attempt * 2)

            for item in data.get("servers", []):
                server = item.get("server", item)

                name = server.get("name")

                if name:
                    key = name.lower()
                    if key not in servers:
                        new_servers += 1
                    servers[key] = item

            if new_servers >= MAX_NEW_SERVERS:
                break

            cursor = data.get("metadata", {}).get("nextCursor")

            print(f"Collected: {len(servers)} servers")

            # SAVE AFTER EVERY PAGE
            save_servers(servers)

            if not cursor:
                break

            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\n\nCollection interrupted by user.")
        print("Saving collected servers...")

        save_servers(servers)

        print(f"Saved: {len(servers)} servers")
        print(f"File: {OUTPUT_FILE}")

        return

    # Final save
    save_servers(servers)

    print("\nCollection completed!")
    print(f"Total servers: {len(servers)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    collect_servers()
