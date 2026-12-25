
import json
import time
from pathlib import Path

import requests

INPUT_FILE = Path("data/all_servers.json")
OUTPUT_FOLDER = Path("data")

VALID_FILE = OUTPUT_FOLDER / "verified_repositories.json"
BROKEN_FILE = OUTPUT_FOLDER / "broken_repositories.json"
MISSING_FILE = OUTPUT_FOLDER / "missing_repositories.json"

def validate_repositories():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        servers = json.load(file)

    verified = []
    broken = []
    missing = []

    session = requests.Session()
    session.headers.update({
        "Accept": "application/vnd.github+json",
        "User-Agent": "MCP-Universe"
    })

    for index, server in enumerate(servers, start=1):
        url = server.get("repository")

        if not url:
            if server.get("source") == "GitHub":
                url = server.get("website")

        if not url:
            missing.append(server)
            continue

        # Only validate GitHub repository URLs
        if "github.com/" not in url:
            verified.append(server)
            continue

        try:
            response = session.get(url, timeout=15)

            if response.status_code == 200:
                verified.append(server)

            elif response.status_code in (404, 410):
                broken.append(server)

            else:
                missing.append(server)

        except requests.RequestException:
            missing.append(server)

        if index % 50 == 0:
            print(f"Checked: {index}/{len(servers)}")

        time.sleep(0.1)

    for path, data in [
        (VALID_FILE, verified),
        (BROKEN_FILE, broken),
        (MISSING_FILE, missing)
    ]:
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

    print("\nAdvanced validation completed!")
    print(f"Verified: {len(verified)}")
    print(f"Broken: {len(broken)}")
    print(f"Missing / Uncertain: {len(missing)}")


if __name__ == "__main__":
    validate_repositories()
