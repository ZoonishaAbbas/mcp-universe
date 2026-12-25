
"""Generate a server health report from saved MCP protocol results."""
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = ROOT / "data" / "protocol_test_results.json"
OUTPUT_DIR = ROOT / "data" / "analysis"
OUTPUT_FILE = OUTPUT_DIR / "health_report.json"


def main():
    if not INPUT_FILE.exists():
        print(f"Protocol results not found: {INPUT_FILE}")
        return

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        results = json.load(file)

    if not isinstance(results, list):
        print("Invalid protocol results format.")
        return

    counts = Counter()
    servers = []

    for item in results:
        if not isinstance(item, dict):
            continue

        status = str(item.get("status", "UNKNOWN")).upper()
        counts[status] += 1

        servers.append({
            "id": item.get("id") or item.get("name") or "unknown",
            "name": item.get("name", "Unknown"),
            "status": status,
        })

    total = len(servers)
    healthy = counts.get("VERIFIED", 0)

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_servers": total,
        "healthy_servers": healthy,
        "health_percentage": round(healthy / total * 100, 2) if total else 0,
        "status_counts": dict(counts),
        "servers": servers,
        "note": (
            "Based on saved protocol verification results. "
            "This is not a live health check or safety certification."
        ),
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print(f"Health report created: {OUTPUT_FILE}")
    print(f"Total servers: {total}")
    print(f"Healthy (VERIFIED): {healthy}")
    print(f"Health percentage: {report['health_percentage']}%")
    print(f"Status counts: {dict(counts)}")


if __name__ == "__main__":
    main()
