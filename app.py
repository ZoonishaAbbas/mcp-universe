
import json
from functools import lru_cache
from pathlib import Path
from collections import Counter

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse

from mcp_universe import CATEGORY_FILES, build_catalog, search_catalog


ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web" / "index.html"

PROTOCOL_FILE = ROOT / "data" / "protocol_test_results.json"
SECURITY_FILE = ROOT / "data" / "security_audit.json"
HEALTH_FILE = ROOT / "data" / "analysis" / "health_report.json"
REGISTRY_FILE = ROOT / "data" / "registry_servers.json"


app = FastAPI(
    title="MCP Universe",
    description="MCP server discovery, verification and security analysis.",
    version="1.0.0",
)


@lru_cache(maxsize=1)
def catalog():
    return build_catalog()


def load_json(path, default=None):
    if default is None:
        default = []

    try:
        if path.exists():
            with path.open("r", encoding="utf-8") as file:
                return json.load(file)
    except (OSError, json.JSONDecodeError):
        pass

    return default


def load_security_results():
    """
    Load security audit records.
    Supports both dictionary and older list formats.
    """
    data = load_json(SECURITY_FILE, {})

    if isinstance(data, dict):
        servers = data.get("servers", [])
        return servers if isinstance(servers, list) else []

    if isinstance(data, list):
        return data

    return []


def get_security_findings(item):
    if not isinstance(item, dict):
        return []

    findings = item.get(
        "security_audit_findings",
        item.get("findings", [])
    )

    return findings if isinstance(findings, list) else []


@app.get("/", response_class=HTMLResponse)
def dashboard():
    if not WEB.exists():
        raise HTTPException(
            status_code=404,
            detail="Dashboard not found"
        )

    return WEB.read_text(encoding="utf-8")


@app.get("/api/stats")
def stats():
    protocol_results = load_json(PROTOCOL_FILE, [])
    security_results = load_security_results()
    security_report = load_json(SECURITY_FILE, {})
    health_report = load_json(HEALTH_FILE, {})

    protocol_counts = Counter(
        str(item.get("status", "UNKNOWN")).upper()
        for item in protocol_results
        if isinstance(item, dict)
    )

    findings = []

    for item in security_results:
        findings.extend(get_security_findings(item))

    severity_counts = Counter(
        str(item.get("severity", "UNKNOWN")).upper()
        for item in findings
        if isinstance(item, dict)
    )

    servers_with_findings = sum(
        1 for item in security_results
        if get_security_findings(item)
    )

    scan_errors = (
        security_report.get("scan_errors", 0)
        if isinstance(security_report, dict)
        else 0
    )

    return {
        "total": len(catalog()),
        "total_servers": len(catalog()),

        "protocol": {
            "total_test_results": len(protocol_results),
            "total_tested": len(protocol_results),
            "verified": protocol_counts.get("VERIFIED", 0),
            "protocol_error": protocol_counts.get("PROTOCOL_ERROR", 0),
            "protocol_errors": protocol_counts.get("PROTOCOL_ERROR", 0),
            "timeout": protocol_counts.get("TIMEOUT", 0),
            "timeouts": protocol_counts.get("TIMEOUT", 0),
            "auth_required": protocol_counts.get("AUTH_REQUIRED", 0),
            "connection_failed": protocol_counts.get(
                "CONNECTION_FAILED", 0
            ),
        },

        "verified": protocol_counts.get("VERIFIED", 0),

        "security": {
            "total_servers_scanned": len(security_results),
            "scanned": len(security_results),
            "servers_with_findings": servers_with_findings,
            "total_findings": len(findings),
            "high": severity_counts.get("HIGH", 0),
            "medium": severity_counts.get("MEDIUM", 0),
            "low": severity_counts.get("LOW", 0),
            "scan_errors": scan_errors,
            "method": security_report.get(
                "method",
                "Heuristic metadata analysis. Findings are not confirmed vulnerabilities."
            ) if isinstance(security_report, dict) else
            "Heuristic metadata analysis. Findings are not confirmed vulnerabilities.",
        },

        "with_findings": servers_with_findings,
        "health": health_report,
        "categories": CATEGORY_FILES,
    }


@app.get("/api/servers")
def servers(
    q: str = Query("", description="Search servers"),
    category: str = Query("", description="Filter by category"),
    source: str = Query("", description="Filter by source"),
    protocol_status: str = Query("", description="Filter by protocol status"),
    min_security: int = Query(0, ge=0, le=100),
    min_quality: int = Query(0, ge=0, le=100),
    limit: int = Query(100, ge=1, le=10000),
    offset: int = Query(0, ge=0),
):
    # Search and other filters are applied here.
    # Protocol status is filtered after transport detection.
    records = search_catalog(
        catalog(),
        q=q,
        category=category,
        source=source,
        protocol_status="",
        min_security=min_security,
        min_quality=min_quality,
    )

    # Load actual security audit server records.
    security_results = load_security_results()
    security_map = {}

    for item in security_results:
        if not isinstance(item, dict):
            continue

        key = str(
            item.get("name") or item.get("id") or ""
        ).casefold()

        if key:
            security_map[key] = item

    # Load original MCP Registry records.
    registry_records = load_json(REGISTRY_FILE, [])
    transport_map = {}

    for record in registry_records:
        if not isinstance(record, dict):
            continue

        server_info = record.get("server", record)

        if not isinstance(server_info, dict):
            continue

        key = str(
            server_info.get("name")
            or server_info.get("id")
            or ""
        ).casefold()

        if not key:
            continue

        transport_type = "UNKNOWN"

        # Check package transport, such as STDIO.
        packages = server_info.get("packages", [])

        for package in packages:
            if not isinstance(package, dict):
                continue

            transport = package.get("transport", {})

            if isinstance(transport, dict):
                found_type = str(
                    transport.get("type", "")
                ).upper()

                if found_type:
                    transport_type = found_type
                    break

        # Check remote transport.
        if transport_type == "UNKNOWN":
            remotes = server_info.get("remotes", [])

            for remote in remotes:
                if not isinstance(remote, dict):
                    continue

                found_type = str(
                    remote.get("type", "")
                ).upper()

                if not found_type:
                    transport = remote.get("transport", {})

                    if isinstance(transport, dict):
                        found_type = str(
                            transport.get("type", "")
                        ).upper()

                if found_type:
                    transport_type = found_type
                    break

        transport_map[key] = transport_type

    # Enrich catalog records.
    enriched = []

    for item in records:
        if not isinstance(item, dict):
            continue

        row = dict(item)

        key = str(
            row.get("name") or row.get("id") or ""
        ).casefold()

        audit = security_map.get(key, {})

        row["security_audit_findings"] = get_security_findings(audit)

        row["transport_type"] = transport_map.get(
            key, "UNKNOWN"
        )

        status = str(
            row.get("protocol_status", "NOT_TESTED")
        ).upper()

        # Clearly distinguish STDIO transport from remote verification.
        if "STDIO" in row["transport_type"]:
            if status == "VERIFIED":
                display_status = "STDIO PACKAGE - REMOTE VERIFIED"
            elif status == "PROTOCOL_ERROR":
                display_status = "STDIO PACKAGE - REMOTE PROTOCOL ERROR"
            elif status == "TIMEOUT":
                display_status = "STDIO PACKAGE - REMOTE TIMEOUT"
            elif status == "AUTH_REQUIRED":
                display_status = "STDIO PACKAGE - REMOTE AUTH REQUIRED"
            elif status == "CONNECTION_FAILED":
                display_status = "STDIO PACKAGE - REMOTE CONNECTION FAILED"
            else:
                display_status = "STDIO PACKAGE - NOT REMOTELY TESTED"

            row["protocol_status_display"] = display_status
        else:
            row["protocol_status_display"] = status

        enriched.append(row)

    # Apply protocol status filter AFTER transport detection.
    if protocol_status:
        requested_status = protocol_status.strip().upper()

        if requested_status == "STDIO":
            enriched = [
                row for row in enriched
                if "STDIO" in str(
                    row.get("transport_type", "")
                ).upper()
            ]
        else:
            enriched = [
                row for row in enriched
                if str(
                    row.get("protocol_status", "NOT_TESTED")
                ).upper() == requested_status
            ]

    total = len(enriched)

    return {
        "total": total,
        "items": enriched[offset:offset + limit],
    }


@app.get("/api/compare")
def compare(
    ids: str = Query(
        ...,
        description="Comma-separated exact server IDs; up to 5"
    )
):
    requested_ids = [
        value.strip()
        for value in ids.split(",")
        if value.strip()
    ]

    if not requested_ids:
        raise HTTPException(
            status_code=400,
            detail="At least one server ID is required"
        )

    if len(requested_ids) > 5:
        raise HTTPException(
            status_code=400,
            detail="Maximum 5 servers can be compared"
        )

    all_records = catalog()
    results = []

    for server_id in requested_ids:
        match = next(
            (
                item for item in all_records
                if str(
                    item.get("name") or item.get("id") or ""
                ).casefold() == server_id.casefold()
            ),
            None,
        )

        if match is None:
            raise HTTPException(
                status_code=404,
                detail=f"Server not found: {server_id}"
            )

        results.append(match)

    return {
        "count": len(results),
        "items": results,
    }
