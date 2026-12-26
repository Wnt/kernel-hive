"""A load test of our own is not a visitor.

A request with the header `X-KH-Load-Test` and the right secret leaves no trace in what the
museum counts: visits, use of the machines, and the telemetry of the page. It is answered like
any other request and gets nothing more: every gate, turn and rate limit stays as it is.

The secret is one line in LOADTEST_TOKEN on labhost (scripts/dev/load-test/README.md says how it
is made). Without that file no request is a test.
"""

from __future__ import annotations

import hmac

from config import LOADTEST_TOKEN

HEADER = "X-KH-Load-Test"
#: What a page reports about itself. In a test it is read, and then dropped.
_REPORTS = frozenset({"/usage", "/clientlog", "/analytics", "/coverage", "/traces", "/logs", "/vitals"})
_BODY_MAX = 256 * 1024


def is_test(headers) -> bool:
    said = headers.get(HEADER)
    if not said:
        return False
    try:
        want = LOADTEST_TOKEN.read_bytes().strip()
    except OSError:
        return False
    return len(want) >= 32 and hmac.compare_digest(want, said.strip().encode("utf-8", "replace"))


def drops(handler, path: str) -> bool:
    """Answers a report of a test without keeping it. Whether this was one."""
    if path not in _REPORTS or not is_test(handler.headers):
        return False
    _, err = handler.read_json_body(_BODY_MAX)
    code, text = (err[0], '{"error":"bad report"}') if err else (200, '{"ok":true,"counted":false}')
    handler._send(code, text, "application/json; charset=utf-8", cache=False)
    return True
