"""Check the lamps and the parts that open in <machine>.near.glb (docs/lab/HQ-LIVE-PARTS.md).

    python3 blender/hq/check_live.py <dir>/gateway.near.glb [more ...]

Reads the glb only, packed or not, and compares its nodes with live_parts.json. Exit status 1 on any fault.
"""

import json
import os
import re
import sys

from check_open import load

HERE = os.path.dirname(os.path.abspath(__file__))
OPENS = ("tray_", "door_", "lid_", "flap_", "lever_")
COLOUR = re.compile(r"#[0-9a-f]{6}")


def spread(names):
    """'load_0..15' is sixteen names."""
    out = []
    for name in names:
        row = re.fullmatch(r"(.+_)(\d+)\.\.(\d+)", name)
        out += [f"{row[1]}{i}" for i in range(int(row[2]), int(row[3]) + 1)] if row else [name]
    return out


def lamp_faults(name, about):
    bad = [k for k in ("on", "red", "amber") if k in about and not COLOUR.fullmatch(about[k])]
    if "on" not in about:
        yield f"{name}: no colour for when it is lit"
    for k in bad:
        yield f"{name}: {k} is not #rrggbb"


def part_faults(name, about, parts):
    opens = about.get("open", {})
    if not (any(opens.get("move", ())) or (any(opens.get("axis", ())) and opens.get("deg"))):
        yield f"{name}: does not move when it opens"
    if not 0 < opens.get("time", 0) <= 5:
        yield f"{name}: no time for opening"
    if not about.get("name"):
        yield f"{name}: no name"
    if about.get("behind", name) not in parts or about.get("behind") == name:
        yield f"{name}: behind {about['behind']}, which is not there"


def faults(j, wanted):
    nodes = {n["name"]: json.loads(n.get("extras", {}).get("hq", "{}")) for n in j["nodes"] if "name" in n}
    lamps = {n: a for n, a in nodes.items() if n.startswith("lamp_")}
    parts = {n: a for n, a in nodes.items() if n.startswith(OPENS) and "open" in a}
    for name, about in lamps.items():
        yield from lamp_faults(name, about)
    for name, about in parts.items():
        yield from part_faults(name, about, parts)
    for name, about in nodes.items():
        if about.get("rides", "") not in ("", *parts) or about.get("rides") == name:
            yield f"{name}: rides {about['rides']}, which is not there"
        if "works" in about and (about["works"] not in parts or not any(about.get("press", ()))):
            yield f"{name}: works {about['works']}, which is not there, or has no press"
    turns = {n: a for n, a in nodes.items() if a.keys() & {"spins", "slides", "runs"}}
    for name, about in turns.items():
        if not about.get("runs") and not any(about.get("spins", ())) and not any(about.get("slides", ())):
            yield f"{name}: neither turns nor slides"
    if wanted is None:
        yield "not in live_parts.json"
        return
    expected = {f"lamp_{n}" for n in spread(wanted["lamps"])} | {*spread(wanted["opens"]), *wanted.get("turns", [])}
    for name in sorted(expected ^ {*lamps, *parts, *turns}):
        yield f"{name}: in the {'list' if name in expected else 'model'} only"


def main(paths):
    with open(f"{HERE}/live_parts.json", encoding="utf-8") as f:
        listed = json.load(f)
    failed = False
    for path in paths:
        machine = os.path.basename(path).split(".")[0]
        found = list(faults(load(path), listed.get(machine)))
        failed |= bool(found)
        print(f"{machine}: {'ok' if not found else ''}", *found, sep="\n  " if found else "")
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
