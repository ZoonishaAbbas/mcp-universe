
import json
from pathlib import Path

INPUT_FILE = Path("data/registry_servers.json")
OUTPUT_FILE = Path("data/registry_metadata.json")


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        records = json.load(file)

    results = []

    for record in records:
        server = record.get("server", {})

        metadata = record.get("_meta", {}).get(
            "io.modelcontextprotocol.registry/official", {}
        )

        remotes = server.get("remotes", [])
        packages = server.get("packages", [])

        results.append({
            "name": server.get("name"),
            "title": server.get("title"),
            "description": server.get("description"),
            "version": server.get("version"),
            "website": server.get("websiteUrl"),
            "remotes": remotes,
            "packages": packages,
            "registry_status": metadata.get("status"),
            "published_at": metadata.get("publishedAt"),
            "updated_at": metadata.get("updatedAt"),
            "is_latest": metadata.get("isLatest")
        })

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("Registry metadata extraction completed!")
    print(f"Total records: {len(results)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
