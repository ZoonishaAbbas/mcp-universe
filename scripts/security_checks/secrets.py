
import re


SECRET_PATTERNS = [
    (
        "Possible API key",
        re.compile(
            r"""(?i)(api[_-]?key)\s*[:=]\s*['"]([^'"]{12,})['"]"""
        ),
        "HIGH"
    ),
    (
        "Possible password",
        re.compile(
            r"""(?i)(password|passwd)\s*[:=]\s*['"]([^'"]{6,})['"]"""
        ),
        "HIGH"
    ),
    (
        "Possible access token",
        re.compile(
            r"""(?i)(access[_-]?token|auth[_-]?token)\s*[:=]\s*['"]([^'"]{12,})['"]"""
        ),
        "HIGH"
    ),
    (
        "Possible GitHub token",
        re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{30,}\b"),
        "CRITICAL"
    ),
    (
        "Possible AWS access key",
        re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
        "CRITICAL"
    ),
    (
        "Private key detected",
        re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        "CRITICAL"
    ),
]


PLACEHOLDERS = {
    "your_api_key",
    "your_password",
    "example",
    "changeme",
    "replace_me",
    "placeholder",
    "xxx",
}


def scan_secrets(text, location="unknown"):
    findings = []

    if not isinstance(text, str):
        return findings

    for title, pattern, severity in SECRET_PATTERNS:
        for match in pattern.finditer(text):
            value = match.group(2) if match.lastindex and match.lastindex >= 2 else match.group(0)

            if value.lower() in PLACEHOLDERS:
                continue

            findings.append({
                "category": "secrets",
                "title": title,
                "severity": severity,
                "location": location,
                "evidence": "Potential secret detected. Value redacted.",
                "verified": False,
                "type": "heuristic"
            })

    return findings
