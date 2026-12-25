
import json
from pathlib import Path

INPUT_FILE = Path("data/all_servers.json")
CATEGORY_FOLDER = Path("categories")

CATEGORIES = {
    "ai": ["ai", "llm", "machine learning", "artificial intelligence", "openai", "claude", "gemini"],
    "databases": ["database", "postgres", "mysql", "mongodb", "redis", "sqlite", "supabase"],
    "browser": ["browser", "playwright", "puppeteer", "chrome", "web scraping", "selenium"],
    "developer-tools": ["developer", "coding", "github", "git", "debug", "code", "terminal"],
    "cloud": ["cloud", "aws", "azure", "google cloud", "docker", "kubernetes"],
    "security": ["security", "authentication", "auth", "encryption", "firewall", "vulnerability"],
    "productivity": ["productivity", "calendar", "email", "notion", "slack", "task", "project management"],
}


def categorize_servers():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        servers = json.load(file)

    categorized = {name: [] for name in CATEGORIES}
    uncategorized = []

    for server in servers:
        text = (
            str(server.get("name", "")) + " " +
            str(server.get("title", "")) + " " +
            str(server.get("description", ""))
        ).lower()

        matched = False

        for category, keywords in CATEGORIES.items():
            if any(keyword in text for keyword in keywords):
                categorized[category].append(server)
                matched = True

        if not matched:
            uncategorized.append(server)

    CATEGORY_FOLDER.mkdir(parents=True, exist_ok=True)

    for category, items in categorized.items():
        output = CATEGORY_FOLDER / f"{category}.json"

        with output.open("w", encoding="utf-8") as file:
            json.dump(items, file, indent=4, ensure_ascii=False)

        print(f"{category}: {len(items)} servers")

    with (CATEGORY_FOLDER / "uncategorized.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(uncategorized, file, indent=4, ensure_ascii=False)

    print(f"\nUncategorized: {len(uncategorized)}")
    print("Categorization completed!")


if __name__ == "__main__":
    categorize_servers()
