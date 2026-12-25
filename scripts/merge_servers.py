
import json
from pathlib import Path

REGISTRY_FILE = Path("data/validated_servers.json")
GITHUB_FILE = Path("data/github_servers.json")
OUTPUT_FILE = Path("data/all_servers.json")


def merge_servers():
    with REGISTRY_FILE.open("r", encoding="utf-8") as file:
        registry_servers = json.load(file)

    with GITHUB_FILE.open("r", encoding="utf-8") as file:
        github_servers = json.load(file)

    all_servers = {}
    duplicates = 0

    # Add Registry servers
    for item in registry_servers:
        server = item.get("server", {})
        name = server.get("name", "").lower()

        if name:
            all_servers[name] = {
                "name": server.get("name"),
                "title": server.get("title"),
                "description": server.get("description"),
                "version": server.get("version"),
                "website": server.get("websiteUrl"),
                "source": "MCP Registry",
                "repository": None
            }

    # Add GitHub repositories
    for repo in github_servers:
        name = repo.get("full_name", "").lower()

        if not name:
            continue

        if name in all_servers:
            duplicates += 1
            continue

        all_servers[name] = {
            "name": repo.get("full_name"),
            "title": repo.get("name"),
            "description": repo.get("description"),
            "version": None,
            "website": repo.get("html_url"),
            "source": "GitHub",
            "repository": repo.get("html_url"),
            "stars": repo.get("stargazers_count"),
            "language": repo.get("language")
        }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            list(all_servers.values()),
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nMerge completed!")
    print(f"Registry entries: {len(registry_servers)}")
    print(f"GitHub entries: {len(github_servers)}")
    print(f"Duplicates skipped: {duplicates}")
    print(f"Total combined entries: {len(all_servers)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    merge_servers()
