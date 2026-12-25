
import asyncio
import json
import os
import shutil
import time
from pathlib import Path

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

INPUT_FILE = DATA_DIR / "registry_metadata.json"
OUTPUT_FILE = DATA_DIR / "protocol_test_results.json"

RECORD_LIMIT = 500
PARALLEL = 20
TIMEOUT = 15


def load_json(path, default):
    candidates = [path, path.with_suffix(".tmp")]
    valid = []

    for candidate in candidates:
        if not candidate.exists():
            continue

        try:
            with candidate.open("r", encoding="utf-8") as f:
                data = json.load(f)

            if isinstance(data, type(default)):
                valid.append((
                    len(data),
                    candidate.stat().st_mtime,
                    data
                ))

        except (OSError, json.JSONDecodeError):
            pass

    if not valid:
        return default

    return max(valid, key=lambda x: (x[0], x[1]))[2]


def save_json(path, data):
    temp = path.with_suffix(".tmp")
    backup = path.with_name(path.stem + "_backup.json")

    if path.exists() and not backup.exists():
        try:
            shutil.copy2(path, backup)
        except OSError:
            pass

    try:
        with temp.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())

        for attempt in range(5):
            try:
                os.replace(temp, path)
                return True
            except PermissionError:
                time.sleep(0.5)

    except OSError as error:
        print("Save error:", error)

    print("Latest results preserved in:", temp)
    return False


def collect_endpoints(records):
    endpoints = {}
    no_endpoint = 0

    for record in records:
        if not isinstance(record, dict):
            no_endpoint += 1
            continue

        name = record.get("name", "Unknown")
        remotes = record.get("remotes", [])

        found = False

        if isinstance(remotes, list):
            for remote in remotes:
                if not isinstance(remote, dict):
                    continue

                url = remote.get("url")

                if not isinstance(url, str):
                    continue

                if not url.startswith(("https://", "http://")):
                    continue

                found = True

                if url not in endpoints:
                    endpoints[url] = {
                        "name": name,
                        "url": url
                    }

                break

        if not found:
            no_endpoint += 1

    return list(endpoints.values()), no_endpoint


async def verify(endpoint, semaphore):

    result = {
        **endpoint,
        "status": "CONNECTION_FAILED",
        "server_name": None,
        "protocol_version": None,
        "tools_count": 0,
        "tools": [],
        "error": []
    }

    async with semaphore:
        try:
            async with asyncio.timeout(TIMEOUT):

                async with streamable_http_client(
                    endpoint["url"]
                ) as (read, write):

                    async with ClientSession(
                        read, write
                    ) as session:

                        response = await session.initialize()
                        tools = await session.list_tools()

                        result.update({
                            "status": "VERIFIED",
                            "server_name": response.server_info.name,
                            "protocol_version": response.protocol_version,
                            "tools_count": len(tools.tools),
                            "tools": [
                                {
                                    "name": tool.name,
                                    "description": tool.description
                                }
                                for tool in tools.tools
                            ]
                        })

        except TimeoutError:
            result["status"] = "TIMEOUT"
            result["error"] = ["15-second timeout"]

        except Exception as error:
            message = f"{type(error).__name__}: {error}"
            lower = message.lower()

            if any(x in lower for x in [
                "401", "403", "unauthorized", "authentication"
            ]):
                result["status"] = "AUTH_REQUIRED"

            elif any(x in lower for x in [
                "connection refused",
                "connecterror",
                "connecttimeout",
                "network is unreachable"
            ]):
                result["status"] = "CONNECTION_FAILED"

            else:
                result["status"] = "PROTOCOL_ERROR"

            result["error"] = [message]

    return result


async def main():

    print("Loading registry records...")

    records = load_json(INPUT_FILE, [])

    if not isinstance(records, list):
        raise ValueError("Invalid registry metadata")

    records = records[5500:6056]

    endpoints, no_endpoint = collect_endpoints(records)

    results = load_json(OUTPUT_FILE, [])

    if not isinstance(results, list):
        raise ValueError("Invalid protocol results")

    # Existing verified URLs are never tested again.
    verified_urls = {
        item.get("url")
        for item in results
        if isinstance(item, dict)
        and item.get("status") == "VERIFIED"
        and item.get("url")
    }

    # Find endpoints that still need testing.
    pending = [
        endpoint
        for endpoint in endpoints
        if endpoint["url"] not in verified_urls
    ]

    print("\n========== VERIFICATION ==========")
    print("Registry records selected:", len(records))
    print("Unique endpoints:", len(endpoints))
    print("Already verified:", len(endpoints) - len(pending))
    print("No endpoint:", no_endpoint)
    print("Remaining to test:", len(pending))

    if not pending:
        print("\nNothing left to verify.")
        return

    semaphore = asyncio.Semaphore(PARALLEL)

    tasks = [
        verify(endpoint, semaphore)
        for endpoint in pending
    ]

    completed = 0

    for future in asyncio.as_completed(tasks):

        result = await future
        url = result["url"]

        # Replace old failed result for this URL.
        existing_index = next(
            (
                i for i, item in enumerate(results)
                if isinstance(item, dict)
                and item.get("url") == url
            ),
            None
        )

        if existing_index is not None:
            results[existing_index] = result
        else:
            results.append(result)

        save_json(OUTPUT_FILE, results)

        completed += 1

        print(
            f"[{completed}/{len(pending)}] "
            f"{result['status']} | {result['name']}",
            flush=True
        )

    print("\n========== FINAL SUMMARY ==========")

    statuses = {}

    for item in results:
        status = item.get("status", "UNKNOWN")
        statuses[status] = statuses.get(status, 0) + 1

    for status, count in sorted(statuses.items()):
        print(f"{status}: {count}")

    print("\nResults saved:", OUTPUT_FILE)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped. Completed results are saved.")
