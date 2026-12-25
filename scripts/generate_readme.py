import json
from pathlib import Path

DATA_FILE = Path("data/all_servers.json")
CATEGORY_FOLDER = Path("categories")
README_FILE = Path("README.md")
CATEGORIES = {
    "ai": "AI & Machine Learning", "databases": "Databases",
    "browser": "Browser Automation", "developer-tools": "Developer Tools",
    "cloud": "Cloud & DevOps", "security": "Security", "productivity": "Productivity",
}


def generate_readme():
    servers = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    lines = ["# MCP Universe", "", "A curated catalog of Model Context Protocol servers, tools, integrations, and resources.", "",
             "## Statistics", "", f"- **Total collected entries:** {len(servers)}", f"- **Categories:** {len(CATEGORIES)}", "",
             "## Categories", ""]
    for slug, title in CATEGORIES.items():
        path = CATEGORY_FOLDER / f"{slug}.json"
        if not path.exists():
            continue
        entries = json.loads(path.read_text(encoding="utf-8"))
        lines.append(f"- [{title}](categories/{slug}.md) ({len(entries)} entries)")
        page = [f"# {title}", "", f"{len(entries)} catalog entries.", ""]
        for server in entries:
            name = server.get("title") or server.get("name") or "Unnamed server"
            description = server.get("description") or "No description available."
            url = server.get("repository") or server.get("website")
            label = f"[{name}]({url})" if url else name
            page.append(f"- **{label}** - {description}")
        (CATEGORY_FOLDER / f"{slug}.md").write_text("\n".join(page) + "\n", encoding="utf-8")
    lines += ["", "## Featured MCP Servers", ""]
    for server in servers[:20]:
        name = server.get("title") or server.get("name") or "Unnamed server"
        desc = server.get("description") or "No description available."
        url = server.get("repository") or server.get("website")
        lines.append(f"- **[{name}]({url})** - {desc}" if url else f"- **{name}** - {desc}")
    lines += ["", "## Dashboard and API", "", "Install dependencies with `python -m pip install -r requirements.txt`, then run `python -m uvicorn app:app --reload`. Open `http://127.0.0.1:8000`. API routes: `/api/stats`, `/api/servers`, `/api/compare`.",
              "", "Security and quality scores summarize available catalog evidence; they are heuristic signals, not certifications. Static checks scan stored tool names and descriptions only. No server code or remote MCP tool is executed.",
              "", "## Contributing", "", "Contributions are welcome! Help discover, verify, and categorize useful MCP servers.",
              "", "## License", "", "This directory is a collection of links and metadata. Individual projects retain their own licenses.", ""]
    README_FILE.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated README and category pages for {len(servers)} entries.")


if __name__ == "__main__":
    generate_readme()
