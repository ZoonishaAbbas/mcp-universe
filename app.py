
"""Read-only FastAPI catalog dashboard; never calls remote MCP servers."""
from __future__ import annotations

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

app = FastAPI(
    title="MCP Universe",
    version="1.0.0",
    description="MCP discovery, protocol verification and security intelligence."
)


@lru_cache(maxsize=1)
def catalog():
    return build_catalog()


def load_json(path, default):
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return default


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return HTMLResponse(WEB.read_text(encoding="utf-8"))


@app.get("/api/stats")
def stats():
    rows = catalog()

    # Protocol verification results
    protocol_results = load_json(PROTOCOL_FILE, [])
    if not isinstance(protocol_results, list):
        protocol_results = []

    protocol_counts = Counter(
        item.get("status", "UNKNOWN")
        for item in protocol_results
        if isinstance(item, dict)
    )

    # Security audit results
    security_data = load_json(SECURITY_FILE, {})
    if not isinstance(security_data, dict):
        security_data = {}

    security_servers = security_data.get("servers", [])
    if not isinstance(security_servers, list):
        security_servers = []

    servers_with_findings = [
        server for server in security_servers
        if isinstance(server, dict) and server.get(
            "security_audit_findings",
            server.get("security_findings", [])
        )
    ]

    total_findings = sum(
        len(server.get(
            "security_audit_findings",
            server.get("security_findings", [])
        ))
        for server in security_servers
        if isinstance(server, dict)
    )

    # Health monitoring results
    health_data = load_json(HEALTH_FILE, {})
    if not isinstance(health_data, dict):
        health_data = {}

    return {
        "total": len(rows),
        "verified": protocol_counts.get("VERIFIED", 0),
        "categories": CATEGORY_FILES,
        "with_findings": len(servers_with_findings),

        "protocol": {
            "total_test_results": sum(protocol_counts.values()),
            "verified": protocol_counts.get("VERIFIED", 0),
            "protocol_error": protocol_counts.get("PROTOCOL_ERROR", 0),
            "auth_required": protocol_counts.get("AUTH_REQUIRED", 0),
            "connection_failed": protocol_counts.get("CONNECTION_FAILED", 0),
            "timeout": protocol_counts.get("TIMEOUT", 0)
        },

        "security": {
            "total_servers_scanned": security_data.get(
                "records", len(security_servers)
            ),
            "servers_with_findings": len(servers_with_findings),
            "total_findings": total_findings,
            "scan_errors": security_data.get("scan_errors", 0),
            "method": security_data.get(
                "method", "Audit report unavailable"
            )
        },

        "health": {
            "total_servers": health_data.get("total_servers", 0),
            "healthy_servers": health_data.get("healthy_servers", 0),
            "health_percentage": health_data.get("health_percentage", 0),
            "status_counts": health_data.get("status_counts", {})
        }
    }


@app.get("/api/servers")
def servers(
    q: str = "",
    category: str = "",
    source: str = "",
    protocol_status: str = "",
    min_security: int = Query(0, ge=0, le=100),
    min_quality: int = Query(0, ge=0, le=100),
    limit: int = Query(6065, ge=1, le=10000),
    offset: int = Query(0, ge=0)
):
    rows = search_catalog(
        catalog(), q, category, source,
        protocol_status, min_security, min_quality
    )

    # Load security audit results
    security_data = load_json(SECURITY_FILE, {})
    if not isinstance(security_data, dict):
        security_data = {}

    audit_servers = security_data.get("servers", [])
    if not isinstance(audit_servers, list):
        audit_servers = []

    # Match audit records using server ID or name
    audit_map = {}

    for server in audit_servers:
        if not isinstance(server, dict):
            continue

        key = str(
            server.get("id") or server.get("name") or ""
        ).casefold()

        if key:
            audit_map[key] = server

    # Attach audit findings to catalog records
    enriched_rows = []

    for row in rows:
        item = dict(row)

        key = str(
            item.get("id") or item.get("name") or ""
        ).casefold()

        audit = audit_map.get(key, {})

        item["security_audit_findings"] = audit.get(
            "security_audit_findings",
            audit.get("security_findings", [])
        )

        item["security_audit_score"] = audit.get("security_audit_score")
        item["security_audit_level"] = audit.get("security_audit_level")
        item["security_audit_summary"] = audit.get("security_audit_summary")
        item["dependency_scan_status"] = audit.get("dependency_scan_status")

        enriched_rows.append(item)

    return {
        "total": len(enriched_rows),
        "items": enriched_rows[offset:offset + limit]
    }


@app.get("/api/compare")
def compare(
    ids: str = Query(..., description="Comma-separated exact server IDs; up to 5")
):
    requested = list(dict.fromkeys(
        part.strip() for part in ids.split(",") if part.strip()
    ))

    if not requested or len(requested) > 5:
        raise HTTPException(400, "Provide between 1 and 5 server IDs.")

    by_id = {
        row["id"].casefold(): row
        for row in catalog()
    }

    missing = [
        name for name in requested
        if name.casefold() not in by_id
    ]

    if missing:
        raise HTTPException(404, {"unknown_ids": missing})

    return {
        "items": [by_id[name.casefold()] for name in requested]
    }
