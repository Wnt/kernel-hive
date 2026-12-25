#!/usr/bin/env python3
"""Permanent neighbour entries for the retronet addresses labhost itself dials.

labhost is a client of a few machines on vmbr-rn: the gateway (chat bots), guests with
an exec, pointer or print service. Their hardware addresses are known, so the kernel
need not ask the bridge who holds the address: `up` pins address -> MAC.

    rn-neigh.py show    what would be pinned, and what the kernel holds now
    rn-neigh.py up      pin them (root; retronet-neigh.service runs it at boot)
    rn-neigh.py down    unpin: the kernel asks the bridge again

The addresses come from the registry (`retronet.address`), the MACs from the gitignored
registry/local.env (RN_<STATION>_MAC, the value the station's own rn-tapnet.sh reads)
and, for the gateway, from its container configuration. A station without a MAC there is
named and skipped.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("KH_REPO", Path(__file__).resolve().parents[2]))
BRIDGE = os.environ.get("RN_BRIDGE", "vmbr-rn")
GATEWAY = ("10.99.0.2", Path(os.environ.get("RN_GATEWAY_CONF", "/etc/pve/lxc/951.conf")))
# Dialled by streamhost (pointer) or the gallery (print); the exec channels are in the registry.
SERVICES = ("hpm477", "slackware", "ubuntu", "w2kalpha")
MAC = re.compile(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}", re.IGNORECASE)


def local_env(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text().splitlines():
        key, eq, value = line.strip().partition("=")
        if eq and MAC.fullmatch(value.strip("\"' ")):
            out[key] = value.strip("\"' ").lower()
    return out


def wanted(stations: Path, env: dict[str, str], gateway: tuple[str, Path]) -> tuple[dict[str, str], list[str]]:
    """({address: mac}, [names without a MAC])."""
    pins, missing = {}, []
    found = MAC.search(gateway[1].read_text()) if gateway[1].exists() else None
    if found:
        pins[gateway[0]] = found.group().lower()
    else:
        missing.append("gateway")
    for path in sorted(stations.glob("*.json")):
        text = path.read_text()
        row = json.loads(text)
        address = (row.get("retronet") or {}).get("address")
        if not address or not (path.stem in SERVICES or f'"exec_host": "{address}"' in text):
            continue
        mac = env.get(f"RN_{path.stem.upper()}_MAC")
        if mac:
            pins[address] = mac
        else:
            missing.append(path.stem)
    return pins, missing


def held() -> dict[str, tuple[str, str]]:
    """{address: (mac, state)} of the kernel's table."""
    r = subprocess.run(["ip", "-j", "neigh", "show", "dev", BRIDGE], capture_output=True, text=True, check=True)
    return {e["dst"]: (e.get("lladdr", "-").lower(), ",".join(e["state"])) for e in json.loads(r.stdout or "[]")}


def main(argv: list[str]) -> int:
    verb = argv[0] if len(argv) == 1 else ""
    if verb not in ("show", "up", "down"):
        print(__doc__, file=sys.stderr)
        return 2
    pins, missing = wanted(ROOT / "registry/stations", local_env(ROOT / "registry/local.env"), GATEWAY)
    now = held()
    for address, mac in pins.items():
        have, state = now.get(address, ("-", "none"))
        if verb == "up":
            cmd = ["ip", "neigh", "replace", address, "lladdr", mac, "dev", BRIDGE, "nud", "permanent"]
            subprocess.run(cmd, check=True)
        elif verb == "down" and "PERMANENT" in state:
            subprocess.run(["ip", "neigh", "del", address, "dev", BRIDGE], check=True)
        note = "" if have in ("-", mac) else "  the bridge answers with ANOTHER address"
        print(f"{address:<12} {state}{note}")  # never the MAC: it is a box-local value
    print(f"rn-neigh: {verb}: {len(pins)} addresses" + (f"; no MAC for: {', '.join(missing)}" if missing else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
