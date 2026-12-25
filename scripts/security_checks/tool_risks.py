
import re


RISK_PATTERNS = [
    ("Command execution", r"\b(shell|terminal|execute command|run command)\b", "HIGH"),
    ("File deletion", r"\b(delete file|remove file|unlink|rmdir)\b", "MEDIUM"),
    ("Filesystem modification", r"\b(write file|modify file|overwrite file)\b", "MEDIUM"),
    ("Credential access", r"\b(password|credentials|secret key|private key)\b", "HIGH"),
    ("Database deletion", r"\b(drop database|drop table|delete records)\b", "HIGH"),
    ("Remote code execution", r"\b(remote code execution|execute arbitrary code)\b", "CRITICAL"),
]


def scan_tool_risks(tools):
    findings = []

    if not isinstance(tools, list):
        return findings

    for tool in tools:
        if not isinstance(tool, dict):
            continue

        name = str(tool.get("name", ""))
        description = str(tool.get("description", ""))
        content = f"{name} {description}"

        for title, pattern, severity in RISK_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                findings.append({
                    "category": "tool_risks",
                    "title": title,
                    "severity": severity,
                    "location": name or "unknown tool",
                    "evidence": "Potentially sensitive tool capability detected.",
                    "verified": False,
                    "type": "heuristic"
                })

    return findings
