
import json
import time
from pathlib import Path

import requests

OUTPUT_FILE = Path("data/github_servers.json")

SEARCH_URL = "https://api.github.com/search/repositories"

QUERIES = [
    "MCP server",
    "Model Context Protocol server",
    "MCP servers",
]

MAX_RESULTS = 1000


def collect_github_servers():
    repositories = {}
    # Keep previously collected repositories if a search query later stops
    # returning them. Newer records replace matching names; no entries prune.
    if OUTPUT_FILE.exists():
        try:
            with OUTPUT_FILE.open("r", encoding="utf-8") as file:
                for repo in json.load(file):
                    full_name = repo.get("full_name")
                    if full_name:
                        repositories[full_name.lower()] = repo
        except (OSError, json.JSONDecodeError):
            print("Existing GitHub file could not be loaded; preserving it and stopping.")
            return

    new_repositories = 0
    headers = {
        "Accept": "application/vnd.github+json"
    }

    try:
        for query in QUERIES:
            print(f"\nSearching GitHub: {query}")

            for page in range(1, 11):
                if new_repositories >= MAX_RESULTS:
                    break

                params = {
                    "q": query,
                    "sort": "stars",
                    "order": "desc",
                    "per_page": 100,
                    "page": page,
                }

                response = requests.get(
                    SEARCH_URL,
                    headers=headers,
                    params=params,
                    timeout=30
                )

                response.raise_for_status()
                data = response.json()

                for repo in data.get("items", []):
                    key = repo["full_name"].lower()
                    if key not in repositories:
                        new_repositories += 1
                    repositories[key] = repo

                print(f"Collected: {len(repositories)} repositories")

                if len(data.get("items", [])) < 100 or new_repositories >= MAX_RESULTS:
                    break

                time.sleep(2)

    except KeyboardInterrupt:
        print("\nCollection interrupted. Saving progress...")

    except requests.RequestException as error:
        print(f"\nGitHub API error: {error}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            list(repositories.values()),
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nGitHub collection completed!")
    print(f"Total repositories: {len(repositories)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    collect_github_servers()
