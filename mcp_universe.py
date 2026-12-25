"""Local, evidence-based catalog helpers. Never connects to MCP endpoints."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CATEGORY_FILES = {
    "ai": "AI & Machine Learning", "databases": "Databases",
    "browser": "Browser Automation", "developer-tools": "Developer Tools",
    "cloud": "Cloud & DevOps", "security": "Security", "productivity": "Productivity",
}

PATTERNS = [
    ("critical", "credential-like-value", re.compile(r"(?i)\b(?:api[_ -]?key|secret|password|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-/+=]{16,}")),
    ("high", "prompt-injection-language", re.compile(r"(?i)\b(?:ignore|disregard) (?:all )?(?:previous|prior|above) instructions\b|\breveal (?:the )?(?:system prompt|secret|credentials)\b")),
    ("high", "destructive-shell-command", re.compile(r"(?i)\b(?:rm\s+-rf\s+[/~]|format\s+[a-z]:|del\s+/s\s+/q|drop\s+database)\b")),
    ("medium", "shell-execution-capability", re.compile(r"(?i)\b(?:exec|execute|run)_?(?:shell|command|script)\b|\b(?:shell|terminal) command\b")),
    ("medium", "filesystem-write-capability", re.compile(r"(?i)\b(?:delete|overwrite|write|modify)_?(?:file|files|directory|filesystem)\b")),
    ("medium", "credential-exfiltration-language", re.compile(r"(?i)\b(?:send|upload|post|exfiltrate)\b.{0,60}\b(?:credentials|secrets|environment variables|private keys)\b")),
]


def load_json(path: Path, default: Any) -> Any:
    try:
        with path.open(encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default


def _index(rows: list[dict], key: str) -> dict[str, dict]:
    return {str(row.get(key, "")).casefold(): row for row in rows if row.get(key)}


def build_catalog() -> list[dict]:
    servers = load_json(DATA / "all_servers.json", [])
    metadata = _index(load_json(DATA / "registry_metadata.json", []), "name")
    protocol = _index(load_json(DATA / "protocol_test_results.json", []), "name")
    verified = _index(load_json(DATA / "analysis" / "verified_servers.json", []), "name")
    quick = _index(load_json(DATA / "quick_scan_results.json", []), "name")
    category_members: dict[str, set[str]] = {}
    for slug in CATEGORY_FILES:
        category_members[slug] = {str(s.get("name", "")).casefold() for s in load_json(DATA.parent / "categories" / f"{slug}.json", [])}

    output = []
    for raw in servers:
        name = str(raw.get("name") or "")
        key = name.casefold()
        meta = metadata.get(key, {})
        proto = protocol.get(key, {})
        verified_row = verified.get(key, {})
        endpoint = (meta.get("remotes") or [{}])[0].get("url")
        scan = quick.get(name.casefold(), {})
        tools = verified_row.get("tools", [])
        tool_text = " ".join(f"{t.get('name', '')} {t.get('description', '')}" for t in tools if isinstance(t, dict))
        findings = []
        for severity, rule, pattern in PATTERNS:
            for match in pattern.finditer(tool_text):
                evidence = "credential-like pattern (matched value redacted)" if rule == "credential-like-value" else match.group(0)[:120]
                findings.append({"severity": severity, "rule": rule, "evidence": evidence})
                if len(findings) >= 20:
                    break
            if len(findings) >= 20:
                break
        findings = _dedupe_findings(findings)
        status = proto.get("status", "NOT_TESTED")
        active = meta.get("registry_status") == "active"
        tool_evidence = bool(tools)
        score = 35 + (25 if status == "VERIFIED" else 0) + (10 if active else 0) + (10 if endpoint and endpoint.startswith("https://") else 0) + (10 if tool_evidence else 0) + (10 if scan.get("status") == "HTTP_RESPONDED" else 0)
        deductions = {"critical": 35, "high": 20, "medium": 8, "low": 3}
        # Metadata and description scans cannot establish runtime safety.
        security = max(0, min(80, score - sum(deductions.get(f["severity"], 0) for f in findings)))
        quality = min(100, (25 if name else 0) + (15 if raw.get("description") else 0) + (10 if raw.get("title") else 0) + (10 if raw.get("website") or raw.get("repository") else 0) + (15 if active else 0) + (25 if status == "VERIFIED" else 0))
        categories = [slug for slug, members in category_members.items() if key in members]
        output.append({**raw, "id": name, "endpoint": endpoint, "categories": categories,
            "registry_status": meta.get("registry_status"), "protocol_status": status,
            "tools_count": proto.get("tools_count", len(tools)),
            "tools": [{"name": str(t.get("name", "")), "description": str(t.get("description", ""))}
                      for t in tools if isinstance(t, dict)],
            "security_score": security,
            "quality_score": quality, "security_findings": findings,
            "score_evidence": {"protocol_test": status, "registry_active": active,
                "https_endpoint": bool(endpoint and endpoint.startswith("https://")),
                "tool_descriptions_scanned": len(tools), "http_scan_status": scan.get("status", "NOT_SCANNED"),
                "limitations": "Static tool-name/description heuristics only; no code execution, permission review, or runtime endpoint assessment."}})
    return output


def _dedupe_findings(findings: list[dict]) -> list[dict]:
    seen = set(); result = []
    for finding in findings:
        marker = (finding["rule"], finding["evidence"].casefold())
        if marker not in seen:
            seen.add(marker); result.append(finding)
    return result


def search_catalog(rows: list[dict], q: str = "", category: str = "", source: str = "", protocol_status: str = "", min_security: int = 0, min_quality: int = 0) -> list[dict]:
    needle = q.casefold().strip()
    result = []
    for row in rows:
        blob = " ".join(str(row.get(k) or "") for k in ("name", "title", "description")).casefold()
        if needle and needle not in blob: continue
        if category and category not in row.get("categories", []): continue
        if source and str(row.get("source", "")).casefold() != source.casefold(): continue
        if protocol_status and str(row.get("protocol_status", "")).casefold() != protocol_status.casefold(): continue
        if int(row.get("security_score", 0)) < min_security or int(row.get("quality_score", 0)) < min_quality: continue
        result.append(row)
    return result
