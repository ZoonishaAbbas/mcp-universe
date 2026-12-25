
import json
from pathlib import Path

INPUT_FILE = Path("data/all_servers.json")
OUTPUT_DIR = Path("data/ecosystem")

CATEGORIES = {
    "mcp_servers": [],
    "mcp_integrations": [],
    "mcp_sdks_frameworks": [],
    "mcp_collections": [],
    "needs_review": []
}


def classify_project(project):
    name = str(project.get("name", "")).lower()
    title = str(project.get("title", "")).lower()
    description = str(project.get("description", "")).lower()

    text = f"{name} {title} {description}"

    # Collections
    if any(word in text for word in [
        "awesome-mcp", "mcp collection",
        "list of mcp servers", "directory of mcp servers"
    ]):
        return "mcp_collections"

    # SDKs and frameworks
    if any(word in text for word in [
        "sdk for model context protocol",
        "build mcp servers",
        "mcp framework",
        "mcp server framework",
        "mcp sdk"
    ]):
        return "mcp_sdks_frameworks"

    # Direct MCP server evidence
    if any(word in text for word in [
        "mcp server", "mcp-server",
        "model context protocol server"
    ]):
        return "mcp_servers"

    # Integrations
    if any(word in text for word in [
        "mcp integration", "with mcp support",
        "mcp support", "mcp compatible"
    ]):
        return "mcp_integrations"

    return "needs_review"


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        projects = json.load(file)

    for project in projects:
        category = classify_project(project)
        CATEGORIES[category].append(project)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for category, items in CATEGORIES.items():
        output_file = OUTPUT_DIR / f"{category}.json"

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(items, file, indent=4, ensure_ascii=False)

        print(f"{category}: {len(items)}")

    print("\nClassification completed!")
    print(f"Total projects: {len(projects)}")


if __name__ == "__main__":
    main()
