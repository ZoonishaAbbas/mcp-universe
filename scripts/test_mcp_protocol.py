
import asyncio
import json
from pathlib import Path

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "registry_metadata.json"
OUTPUT_FILE = BASE_DIR / "data" / "protocol_test_results.json"

BATCH_SIZE = 50


def extract_errors(error):
    errors = []

    def process(exc):
        if isinstance(exc, BaseExceptionGroup):
            for sub_error in exc.exceptions:
                process(sub_error)
        else:
            errors.append(
                f"{type(exc).__name__}: {exc}"
            )

    process(error)
    return errors


def classify_error(errors):
    message = " ".join(errors).lower()

    auth_words = [
        "authentication required",
        "unauthorized",
        "invalid or missing mcp token",
        "401",
        "403",
    ]

    connection_words = [
        "connection refused",
        "connection timeout",
        "connecterror",
        "connecttimeout",
        "network is unreachable",
        "name or service not known",
    ]

    if any(word in message for word in auth_words):
        return "AUTH_REQUIRED"

    if any(word in message for word in connection_words):
        return "CONNECTION_FAILED"

    return "PROTOCOL_ERROR"


async def _test_endpoint(name, url):

    result = {
        "name": name,
        "url": url,
        "status": "CONNECTION_FAILED",
        "server_name": None,
        "protocol_version": None,
        "tools_count": 0,
        "tools": [],
        "error": []
    }

    try:
        async with streamable_http_client(url) as (
            read_stream,
            write_stream
        ):
            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                response = await session.initialize()

                result["server_name"] = response.server_info.name
                result["protocol_version"] = response.protocol_version

                tools = await session.list_tools()

                result["tools_count"] = len(tools.tools)

                result["tools"] = [
                    {
                        "name": tool.name,
                        "description": tool.description
                    }
                    for tool in tools.tools
                ]

                result["status"] = "VERIFIED"

    except Exception as error:

        errors = extract_errors(error)

        result["status"] = classify_error(errors)
        result["error"] = errors

    return result


def save_results(results):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )


async def main():

    print("Loading Registry metadata...")

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        servers = json.load(file)

    # Load previous results
    if OUTPUT_FILE.exists():

        with open(
            OUTPUT_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            results = json.load(file)

    else:
        results = []

    # Skip already tested endpoints
    tested_urls = {
        item["url"]
        for item in results
        if item.get("url")
    }

    pending = []

    for server in servers:

        name = server.get("name", "Unknown")
        remotes = server.get("remotes", [])

        if not isinstance(remotes, list):
            continue

        for remote in remotes:

            if not isinstance(remote, dict):
                continue

            url = remote.get("url")

            if not url:
                continue

            if url in tested_urls:
                continue

            pending.append((name, url))
            tested_urls.add(url)

    batch = pending[:BATCH_SIZE]

    print("\n========== BATCH INFORMATION ==========")
    print("Previously tested:", len(results))
    print("Remaining endpoints:", len(pending))
    print("This batch:", len(batch))

    for index, (name, url) in enumerate(batch, start=1):

        print(f"\nTesting {index}/{len(batch)}: {name}")
        print("Endpoint:", url)

        result = await _test_endpoint(name, url)

        results.append(result)

        # Save immediately after each endpoint
        save_results(results)

        print("Status:", result["status"])

        if result["status"] == "VERIFIED":

            print("Server:", result["server_name"])
            print("Protocol:", result["protocol_version"])
            print("Tools:", result["tools_count"])

        else:

            for error in result["error"]:
                print("Error:", error)

        await asyncio.sleep(1)

    # Final summary
    print("\n========== TEST SUMMARY ==========")

    print("Total results:", len(results))

    statuses = [
        "VERIFIED",
        "AUTH_REQUIRED",
        "PROTOCOL_ERROR",
        "CONNECTION_FAILED"
    ]

    for status in statuses:

        count = sum(
            1 for item in results
            if item.get("status") == status
        )

        print(f"{status}: {count}")

    print("\nNew endpoints tested:", len(batch))
    print("Results saved to:", OUTPUT_FILE)

    if not pending:
        print("\nAll available endpoints have been tested.")

    elif len(pending) > len(batch):
        print("\nMore endpoints remain for the next batch.")


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nTesting interrupted by user.")
        print("Previously saved results are safe.")


