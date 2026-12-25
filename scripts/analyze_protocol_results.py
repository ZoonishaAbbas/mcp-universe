
import json
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "protocol_test_results.json"
OUTPUT_DIR = BASE_DIR / "data" / "analysis"


def load_data():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"File not found: {INPUT_FILE}")

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, dict):
        data = data.get("results", [])

    if not isinstance(data, list):
        raise ValueError("Expected a JSON list of test results.")

    return [item for item in data if isinstance(item, dict)]


def save_json(filename, data):
    output_file = OUTPUT_DIR / filename
    temp_file = output_file.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    temp_file.replace(output_file)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    records = load_data()

    verified = []
    protocol_errors = []
    auth_required = []
    tool_statistics = []

    statuses = Counter()
    protocol_versions = Counter()
    error_types = Counter()
    total_tools = 0

    for record in records:
        status = str(record.get("status", "UNKNOWN")).upper()
        statuses[status] += 1

        if status == "VERIFIED":
            verified.append(record)

            tools = record.get("tools", [])
            if not isinstance(tools, list):
                tools = []

            tool_count = record.get("tools_count", len(tools))
            if not isinstance(tool_count, int):
                tool_count = len(tools)

            total_tools += tool_count

            version = record.get("protocol_version")
            if version:
                protocol_versions[str(version)] += 1

            tool_statistics.append({
                "name": record.get("name"),
                "server_name": record.get("server_name"),
                "url": record.get("url"),
                "tools_count": tool_count,
                "tool_names": [
                    tool.get("name")
                    for tool in tools
                    if isinstance(tool, dict) and tool.get("name")
                ]
            })

        elif status == "PROTOCOL_ERROR":
            protocol_errors.append(record)
            error = str(record.get("error", "Unknown error"))
            error_types[error] += 1

        elif status == "AUTH_REQUIRED":
            auth_required.append(record)

    total = len(records)
    verified_count = len(verified)

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_tested": total,
        "status_counts": dict(statuses),
        "verified_percentage": round(
            verified_count / total * 100, 2
        ) if total else 0,
        "verified_servers": verified_count,
        "protocol_errors": len(protocol_errors),
        "auth_required": len(auth_required),
        "total_tools": total_tools,
        "average_tools_per_verified_server": round(
            total_tools / verified_count, 2
        ) if verified_count else 0,
        "protocol_versions": dict(protocol_versions),
        "most_common_errors": [
            {"error": error, "count": count}
            for error, count in error_types.most_common(20)
        ]
    }

    save_json("verified_servers.json", verified)
    save_json("protocol_errors.json", protocol_errors)
    save_json("auth_required_servers.json", auth_required)
    save_json("server_tool_statistics.json", tool_statistics)
    save_json("verification_report.json", report)

    print("\n========== ANALYSIS COMPLETE ==========")
    print(f"Total tested: {total}")
    print(f"Verified: {verified_count}")
    print(f"Protocol errors: {len(protocol_errors)}")
    print(f"Authentication required: {len(auth_required)}")
    print(f"Total tools discovered: {total_tools}")
    print(f"\nOutput folder: {OUTPUT_DIR}")
    print("\n5 analysis files created successfully.")


if __name__ == "__main__":
    main()
