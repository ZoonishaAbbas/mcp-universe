
import re


PERMISSION_PATTERNS = [
    (
        "Filesystem access",
        r"\b(filesystem|file system|read files|write files|directory access)\b",
        "MEDIUM"
    ),
    (
        "Network access",
        r"\b(network access|http requests|internet access|outbound connections)\b",
        "MEDIUM"
    ),
    (
        "Database access",
        r"\b(database access|database connection|sql query|database write)\b",
        "MEDIUM"
    ),
    (
        "Shell access",
        r"\b(shell access|terminal access|command execution)\b",
        "HIGH"
    ),
    (
        "Credential access",
        r"\b(credential access|environment secrets|api keys|password access)\b",
        "HIGH"
    ),
    (
        "Administrative access",
        r"\b(root access|administrator privileges|sudo|system privileges)\b",
        "CRITICAL"
    ),
]


def scan_permissions(metadata):
    findings = []

    if not isinstance(metadata, dict):
        return findings

    content = str(metadata).lower()

    for title, pattern, severity in PERMISSION_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            findings.append({
                "category": "permissions",
                "title": title,
                "severity": severity,
                "location": metadata.get("name", "unknown server"),
                "evidence": "Potential permission requirement found in metadata.",
                "verified": False,
                "type": "heuristic"
            })

    return findings
