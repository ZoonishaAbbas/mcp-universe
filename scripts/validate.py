
import json
from pathlib import Path

INPUT_FILE = Path("data/registry_servers.json")
OUTPUT_FILE = Path("data/validated_servers.json")


def validate_servers():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        servers = json.load(file)

    valid_servers = []
    seen = set()

    duplicates = 0
    missing_data = 0

    for item in servers:
        server = item.get("server", {})

        name = server.get("name")
        description = server.get("description")

        if not name or not description:
            missing_data += 1
            continue

        key = name.lower()

        if key in seen:
            duplicates += 1
            continue

        seen.add(key)

        valid_servers.append(item)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            valid_servers,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nValidation completed!")
    print(f"Original entries: {len(servers)}")
    print(f"Valid entries: {len(valid_servers)}")
    print(f"Duplicates: {duplicates}")
    print(f"Missing data: {missing_data}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    validate_servers()
