#!/usr/bin/env python3
"""Check that every link in README.md still resolves.

Responses are grouped into four buckets: ok (2xx/3xx), blocked (401, 403,
418, 429, 451 — publishers that reject automated clients), dead (404, 410),
and errors (5xx and network failures, often transient). Only dead links
fail the run; pass --strict to fail on errors as well.
"""

import argparse
import concurrent.futures
import re
import sys
import urllib.error
import urllib.request

ENTRY = re.compile(r"^- \[(?P<name>[^\]]+)\]\((?P<url>https?://[^)\s]+)\) — ", re.M)
USER_AGENT = (
    "Mozilla/5.0 (compatible; awesome-papers-link-checker; "
    "+https://github.com/FindLyTen/awesome-papers)"
)
BLOCKED = {401, 403, 418, 429, 451}
DEAD = {404, 410}


def probe(url: str, timeout: float):
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"}
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return url, response.status
        except urllib.error.HTTPError as error:
            if method == "HEAD":
                continue
            return url, error.code
        except Exception:
            if method == "HEAD":
                continue
            return url, None
    return url, None


def main() -> int:
    parser = argparse.ArgumentParser(description="Check links in an awesome list.")
    parser.add_argument("readme", nargs="?", default="README.md")
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--concurrency", type=int, default=16)
    parser.add_argument("--limit", type=int, default=0, help="check only the first N entries")
    parser.add_argument("--strict", action="store_true", help="fail on errors as well as dead links")
    args = parser.parse_args()

    with open(args.readme, encoding="utf-8") as handle:
        entries = [(match.group("name"), match.group("url")) for match in ENTRY.finditer(handle.read())]
    if args.limit:
        entries = entries[: args.limit]
    if not entries:
        print(f"no entries found in {args.readme}", file=sys.stderr)
        return 2

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [pool.submit(probe, url, args.timeout) for _, url in entries]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    names = {url: name for name, url in entries}
    ok = blocked = dead = errors = 0
    problems = []
    for url, status in sorted(results):
        label = f"{status or 'no response'}\t{names[url]}\t{url}"
        if status is not None and 200 <= status < 400:
            ok += 1
        elif status in BLOCKED:
            blocked += 1
        elif status in DEAD:
            dead += 1
            problems.append("DEAD " + label)
        else:
            errors += 1
            problems.append("ERROR " + label)

    print(f"{len(results)} links: {ok} ok, {blocked} blocked, {dead} dead, {errors} errors")
    for line in problems:
        print(line)
    return 1 if dead or (args.strict and errors) else 0


if __name__ == "__main__":
    sys.exit(main())