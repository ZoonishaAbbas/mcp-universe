
import re


CONFIG_PATTERNS = [
    (
        "Debug mode enabled",
        r"""(?i)["']?debug["']?\s*[:=]\s*(true|1)""",
        "MEDIUM"
    ),
    (
        "Wildcard host binding",
        r"""(?i)["']?(host|bind)["']?\s*[:=]\s*["']0\.0\.0\.0["']""",
        "MEDIUM"
    ),
    (
        "TLS verification disabled",
        r"""(?i)(verify\s*=\s*false|rejectUnauthorized\s*:\s*false)""",
        "HIGH"
    ),
    (
        "Credentials in configuration",
        r"""(?i)["']?(password|api_key|secret|access_token)["']?\s*[:=]\s*["'][^"']{6,}["']""",
        "HIGH"
    ),
    (
        "Wildcard CORS",
        r"""(?i)allow_origins\s*[:=]\s*\[\s*["']\*["']""",
        "MEDIUM"
    ),
]


def scan_config(text, location="unknown"):
    findings = []

    if not isinstance(text, str):
        return findings

    for title, pattern, severity in CONFIG_PATTERNS:
        if re.search(pattern, text):
            findings.append({
                "category": "configuration",
                "title": title,
                "severity": severity,
                "location": location,
                "evidence": "Potentially unsafe configuration detected.",
                "verified": False,
                "type": "heuristic"
            })

    return findings
