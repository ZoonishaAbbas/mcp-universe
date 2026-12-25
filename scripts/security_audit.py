
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mcp_universe import build_catalog

from scripts.security_checks.secrets import scan_secrets
from scripts.security_checks.tool_risks import scan_tool_risks
from scripts.security_checks.permissions import scan_permissions
from scripts.security_checks.config_check import scan_config
from scripts.security_checks.dependency_check import scan_dependencies


OUTPUT = ROOT / "data" / "security_audit.json"

SEVERITY_PENALTIES = {
    "CRITICAL": 35,
    "HIGH": 15,
    "MEDIUM": 7,
    "LOW": 2
}


def calculate_score(findings):
    score = 100

    for item in findings:
        severity = str(item.get("severity", "LOW")).upper()
        score -= SEVERITY_PENALTIES.get(severity, 0)

    return max(0, score)


def get_risk_level(score):
    if score < 40:
        return "CRITICAL"
    if score < 70:
        return "HIGH"
    if score < 90:
        return "MEDIUM"
    return "LOW"


def remove_duplicates(findings):
    unique = []
    seen = set()

    for item in findings:
        if not isinstance(item, dict):
            continue

        key = (
            item.get("category"),
            item.get("title"),
            item.get("location")
        )

        if key not in seen:
            seen.add(key)
            unique.append(item)

    return unique


def audit_server(row):
    name = row.get("name", "Unknown")
    findings = []

    # Preserve existing findings.
    old_findings = row.get("security_findings", [])

    if isinstance(old_findings, list):
        findings.extend(old_findings)

    # Scan available catalog metadata.
    metadata_text = json.dumps(
        row,
        ensure_ascii=False,
        default=str
    )

    findings.extend(
        scan_secrets(metadata_text, name)
    )

    findings.extend(
        scan_config(metadata_text, name)
    )

    # Analyze MCP tools.
    findings.extend(
        scan_tool_risks(row.get("tools", []))
    )

    # Analyze possible permissions.
    findings.extend(
        scan_permissions(row)
    )

    # Dependencies are scanned only if actual data exists.
    dependency_fields = [
        "dependencies",
        "requirements",
        "packages"
    ]

    dependency_data = None

    for field in dependency_fields:
        if field in row and row[field]:
            dependency_data = row[field]
            break

    if dependency_data is not None:
        findings.extend(
            scan_dependencies(dependency_data)
        )
        dependency_status = "SCANNED_HEURISTICALLY"
    else:
        dependency_status = "NOT_SCANNED_NO_DATA"

    findings = remove_duplicates(findings)

    severity_counts = {
        level: sum(
            1 for item in findings
            if str(item.get("severity", "")).upper() == level
        )
        for level in SEVERITY_PENALTIES
    }

    score = calculate_score(findings)

    result = dict(row)

    # Keep the original catalog score unchanged.
    result["security_audit_findings"] = findings
    result["security_audit_score"] = score
    result["security_audit_level"] = get_risk_level(score)
    result["security_audit_summary"] = severity_counts
    result["dependency_scan_status"] = dependency_status

    return result


def main():
    rows = build_catalog()

    audited = []
    errors = []

    print(f"Starting security audit of {len(rows)} records...")

    for index, row in enumerate(rows, 1):
        try:
            audited.append(audit_server(row))

        except Exception as error:
            errors.append({
                "server": row.get("name", "Unknown"),
                "error": str(error)
            })

            # Preserve the record even if its scan fails.
            result = dict(row)
            result["security_audit_status"] = "SCAN_ERROR"
            audited.append(result)

        if index % 100 == 0:
            print(f"Progress: {index}/{len(rows)}")

    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "records": len(audited),
        "records_with_findings": sum(
            bool(row.get("security_audit_findings"))
            for row in audited
        ),
        "scan_errors": len(errors),
        "dependency_scan_note": (
            "Dependency analysis runs only when dependency metadata "
            "is available. No live vulnerability database is queried."
        ),
        "method": (
            "Heuristic analysis of stored metadata, tool descriptions, "
            "configuration indicators and available dependency data. "
            "No source code collection, network calls or code execution."
        ),
        "limitations": [
            "Source code is not scanned.",
            "Missing dependency data is not considered safe.",
            "Heuristic findings are not confirmed vulnerabilities.",
            "A clean scan does not prove a server is secure.",
            "No live CVE database verification is performed."
        ],
        "errors": errors,
        "servers": audited
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    temporary = OUTPUT.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    temporary.replace(OUTPUT)

    print("\n========== SECURITY AUDIT COMPLETE ==========")
    print("Records:", len(audited))
    print("Records with findings:", summary["records_with_findings"])
    print("Scan errors:", len(errors))
    print("Report:", OUTPUT)


if __name__ == "__main__":
    main()
