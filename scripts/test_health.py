#!/usr/bin/env python3
"""HTTP /health probe with explicit timeout, max response byte cap, UTF-8 decoding, and PASS/FAIL exit code."""

from __future__ import annotations

import sys
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, build_opener


DEFAULT_URL = "http://127.0.0.1:8080/health"
MAX_BYTES = 4096
_OPENER = build_opener(ProxyHandler({}))


def check_health(url: str = DEFAULT_URL, timeout: float = 2.0) -> tuple[bool, int | None, str]:
    try:
        with _OPENER.open(url, timeout=timeout) as response:
            status = response.status
            body = response.read(MAX_BYTES).decode("utf-8").strip()
            return (status == 200, status, body)
    except HTTPError as exc:
        return (False, exc.code, str(exc))
    except (URLError, TimeoutError, UnicodeError, OSError) as exc:
        return (False, None, str(exc))


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    url = args[0] if args else DEFAULT_URL
    ok, status, body = check_health(url)
    if not ok:
        print(f"FAIL: status={status} detail={body}", file=sys.stderr)
        return 1
    print(f"PASS: status={status} body={body}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
