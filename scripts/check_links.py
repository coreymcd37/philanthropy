#!/usr/bin/env python3
"""Check the links in this repository's Markdown files.

Looks at every Markdown link in the repository, makes sure links to local
files point at files that exist, and requests each outside URL. A link is
reported as broken when the page is gone (404 or 410), the host cannot be
reached, or a local file is missing. Sites that refuse automated requests
(401, 403, 429) or are slow to answer are listed as warnings instead, since
they often still work in a browser.

Usage:
    python3 scripts/check_links.py

Exit status is 1 if any link is broken, otherwise 0.
"""

import concurrent.futures
import os
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules"}
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
TIMEOUT = 20
RETRIES = 2
WARNING_STATUSES = {401, 403, 429, 999}


def markdown_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            if name.lower().endswith(".md"):
                yield Path(dirpath) / name


def collect_links():
    """Return {target: [locations]} for every Markdown link."""
    links = {}
    for path in markdown_files():
        rel = path.relative_to(ROOT).as_posix()
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in LINK_RE.finditer(line):
                target = match.group(1)
                links.setdefault((path, target), []).append(f"{rel}:{lineno}")
    return links


def check_local(source, target):
    file_part = unquote(target.split("#", 1)[0])
    if not file_part:
        return "ok", "anchor in the same file"
    resolved = (source.parent / file_part).resolve()
    if resolved.exists():
        return "ok", "local file found"
    return "broken", "local file not found"


def check_external(url):
    last_detail = ""
    for attempt in range(RETRIES + 1):
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                status = response.status
                final = response.geturl()
            detail = f"HTTP {status}"
            if final.rstrip("/") != url.rstrip("/"):
                detail += f" (redirected to {final})"
            return "ok", detail
        except urllib.error.HTTPError as error:
            if error.code in (404, 410):
                return "broken", f"HTTP {error.code}"
            if error.code in WARNING_STATUSES:
                return "warning", f"HTTP {error.code}; the site may block automated checks"
            if 500 <= error.code < 600 and attempt < RETRIES:
                last_detail = f"HTTP {error.code}"
                time.sleep(2)
                continue
            if 500 <= error.code < 600:
                return "warning", f"HTTP {error.code}; server error, may be temporary"
            return "warning", f"HTTP {error.code}"
        except (socket.timeout, TimeoutError):
            last_detail = "timed out"
        except urllib.error.URLError as error:
            reason = error.reason
            if isinstance(reason, socket.gaierror):
                return "broken", "host name could not be found"
            if isinstance(reason, (socket.timeout, TimeoutError)):
                last_detail = "timed out"
            elif isinstance(reason, ssl.SSLError):
                last_detail = f"TLS error: {reason}"
            else:
                last_detail = f"connection failed: {reason}"
        except Exception as error:  # noqa: BLE001 - report anything unexpected as a warning
            last_detail = f"unexpected error: {error}"
        if attempt < RETRIES:
            time.sleep(2)
    return "warning", last_detail


def main():
    links = collect_links()
    results = []
    external = {}

    for (source, target), locations in links.items():
        parsed = urlparse(target)
        if parsed.scheme in ("http", "https"):
            external.setdefault(target, []).extend(locations)
        elif parsed.scheme in ("mailto", "tel"):
            continue
        else:
            status, detail = check_local(source, target)
            results.append((status, target, detail, locations))

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(check_external, url): url for url in external}
        for future in concurrent.futures.as_completed(futures):
            url = futures[future]
            status, detail = future.result()
            results.append((status, url, detail, external[url]))

    results.sort(key=lambda r: ({"broken": 0, "warning": 1, "ok": 2}[r[0]], r[1]))
    broken = [r for r in results if r[0] == "broken"]
    warnings = [r for r in results if r[0] == "warning"]

    for status, target, detail, locations in results:
        print(f"{status.upper():7} {target}  [{detail}]  ({', '.join(sorted(set(locations)))})")

    summary = (
        f"Checked {len(results)} links: "
        f"{len(results) - len(broken) - len(warnings)} ok, "
        f"{len(warnings)} warnings, {len(broken)} broken."
    )
    print()
    print(summary)

    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as fh:
            fh.write("## Link check\n\n" + summary + "\n\n")
            for heading, group in (("Broken", broken), ("Warnings", warnings)):
                if group:
                    fh.write(f"### {heading}\n\n")
                    for _, target, detail, locations in group:
                        fh.write(f"- {target} — {detail} ({', '.join(sorted(set(locations)))})\n")
                    fh.write("\n")

    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
