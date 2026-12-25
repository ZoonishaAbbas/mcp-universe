
import re


def scan_dependencies(dependencies):
    findings = []

    if not isinstance(dependencies, (list, dict)):
        return findings

    if isinstance(dependencies, dict):
        dependencies = [
            {"name": name, "version": version}
            for name, version in dependencies.items()
        ]

    for dependency in dependencies:
        if isinstance(dependency, str):
            name = dependency
            version = ""

        elif isinstance(dependency, dict):
            name = str(dependency.get("name", ""))
            version = str(dependency.get("version", ""))

        else:
            continue

        if not name:
            continue

        if re.search(r"(https?://|git\+|github\.com/)", name, re.I):
            findings.append({
                "category": "dependencies",
                "title": "External dependency source",
                "severity": "MEDIUM",
                "location": name,
                "evidence": "Dependency uses an external URL or Git source.",
                "verified": False,
                "type": "heuristic"
            })

        if not version or version in ("*", "latest"):
            findings.append({
                "category": "dependencies",
                "title": "Unpinned dependency",
                "severity": "LOW",
                "location": name,
                "evidence": "Dependency does not specify an exact version.",
                "verified": False,
                "type": "heuristic"
            })

    return findings
