"""The hardware-plane check: a station's `mfp` block vs its fixture and pointer.

A station with physical parts beyond its screen (the HP M477 printer: doors,
trays, paper, the output bin, soft keys) serves them as an HTTP API on a
loopback port, and the HTTPS origin's /mfp/<station>/ route proxies an
allowlist of it. The port is written in two places on purpose -- the registry
(`mfp.port`, rendered into tiles.json for the route) and the fixture
(`SH_MFP_PORT`, what the launcher starts the front end on) -- so a drift between
them is a route that proxies to nothing. Pin them here.
"""

from __future__ import annotations

from typing import Any

from .pointer_rules import OUT_OF_BAND_POINTER_METHODS
from .validate_schema import fail

MFP_KEYS = ("port", "api")


def validate_mfp(rows: list[dict[str, Any]], errors: list[str]) -> None:
    ports: dict[int, str] = {}
    for row in rows:
        block = row.get("mfp")
        method = row.get("stream", {}).get("pointer", {}).get("method")
        if method in OUT_OF_BAND_POINTER_METHODS and not isinstance(block, dict):
            fail(
                errors,
                row,
                f"stream.pointer.method {method!r} delivers touch over the station's hardware "
                "plane (/mfp/<station>/api/touch), but the entry declares no `mfp` block",
            )
        if block is None:
            continue
        if not isinstance(block, dict):
            fail(errors, row, "mfp must be an object")
            continue
        unknown = sorted(set(block) - set(MFP_KEYS))
        if unknown:
            fail(errors, row, f"mfp has unknown key(s) {unknown}; allowed: {list(MFP_KEYS)}")
        if row.get("stream", {}).get("transport") != "streamhost":
            fail(errors, row, "mfp (a hardware plane) needs a running streamhost station")
        port = block.get("port")
        if not isinstance(port, int) or isinstance(port, bool) or not 1024 <= port <= 65535:
            fail(errors, row, f"mfp.port must be an integer 1024-65535, got {port!r}")
            continue
        if port in ports:
            fail(errors, row, f"mfp.port {port} is already the hardware plane of {ports[port]}")
        ports[port] = row["id"]
        fixture = row.get("_fixtureEnv")
        if fixture is not None and fixture.get("SH_MFP_PORT") != str(port):
            fail(
                errors,
                row,
                f"mfp.port is {port} but the station.env.fixture says SH_MFP_PORT="
                f"{fixture.get('SH_MFP_PORT')!r}: the launcher would start the front end on one "
                "port and the /mfp/ route would proxy to the other",
            )
