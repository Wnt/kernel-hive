"""Check <unit>.open.glb files against the shared form (docs/lab/HQ-MODELS.md, "Machines that open").

    python3 blender/hq/check_open.py [--motion] [--table] <dir>/pet2001.open.glb [more ...]

Reads the glb only, packed or not. Beside it, <machine>.near.glb is used if it is there: at step 0
the open unit must fill the same box as the near groups it replaces. --motion also runs the steps in Blender
(check_motion.py; some seconds a unit) and tells which parts pass through each other; --table
tells which parts leave the table or enter the walls of a museum niche (check_table.py). Exit status 1 on any fault.
"""

import glob
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = {"tris": 120_000, "draws": 80, "MB packed": 6}


def load(path):
    with open(path, "rb") as f:
        head = f.read(20)
        return json.loads(f.read(struct.unpack_from("<I", head, 12)[0]))


def boxes(j):
    """World box of every mesh node at rest; nodes of these files are never turned."""
    out = {}

    def walk(i, at, size):
        n = j["nodes"][i]
        at = [a + s * t for a, s, t in zip(at, size, n.get("translation", (0, 0, 0)))]
        size = [a * b for a, b in zip(size, n.get("scale", (1, 1, 1)))]
        if "mesh" in n:
            acc = [j["accessors"][p["attributes"]["POSITION"]] for p in j["meshes"][n["mesh"]]["primitives"]]
            ends = [[a + s * v for a, s, v in zip(at, size, x[m])] for x in acc for m in ("min", "max")]
            out[n["name"]] = [[f(e[k] for e in ends) for k in range(3)] for f in (min, max)]
        for c in n.get("children", []):
            walk(c, at, size)

    for i in j["scenes"][j.get("scene", 0)]["nodes"]:
        walk(i, [0] * 3, [1] * 3)
    return out


def union(bs):
    return [[f(b[m][k] for b in bs) for k in range(3)] for m, f in ((0, min), (1, max))]


def entry(unit):
    """(machine id, entry) of the machines/<id>/spec.json that lists this unit under "open"."""
    for p in sorted(glob.glob(f"{HERE}/machines/*/spec.json")):
        with open(p, encoding="utf-8") as f:
            for e in json.load(f).get("open", []):
                if e.get("unit") == unit:
                    return os.path.basename(os.path.dirname(p)), e
    return None, None


def check(path):
    unit, j, bad = os.path.basename(path)[: -len(".open.glb")], load(path), []
    data = {n["name"]: json.loads(n["extras"]["hq"]) for n in j["nodes"] if "hq" in n.get("extras", {})}
    root = data.pop("machine", None)
    if not root:
        return unit, ["no node called machine with an hq extra"], {}
    steps, used = root["steps"], {m["step"] for m in root["motions"]}
    for pid, p in data.items():
        if not re.fullmatch(r"[a-z][a-z0-9]*(_[a-z0-9]+)*", pid):
            bad.append(f"{pid}: ids are lower case with underscores")
        used |= {m["step"] for m in p["motions"]}
        if any(
            not math.isfinite(x) for m in p["motions"] for x in [*m.get("move", ()), *m.get("at", ()), m.get("deg", 0)]
        ):
            bad.append(f"{pid}: motion is not a number")
    words = [("step", s) for s in steps] + [(i, t) for i, p in data.items() for t in (p["name"], p.get("note", ""))]
    bad += [f"{i}: is this English? {t!r}" for i, t in words if re.search("[äöåÄÖÅ]", t)]
    bad += [f"{i}: no name" for i, p in data.items() if not p["name"].strip()]
    bad += [f"{i}: no description ({p['name']})" for i, p in data.items() if not p.get("note", "").strip()]
    names = [p["name"] for p in data.values()]
    bad += [f"two parts are called {n!r}" for n in sorted({n for n in names if names.count(n) > 1})]
    if used != set(range(1, len(steps) + 1)):
        bad.append(f"steps {sorted(used)} have motions, but {len(steps)} are named")
    for c in root.get("cables", []):
        bad += [f"cable end on {e['node']!r}, which is not a part" for e in (c["a"], c["b"]) if e["node"] not in data]
    prims = [p for m in j["meshes"] for p in m["primitives"]]
    size = {"tris": sum(j["accessors"][p["indices"]]["count"] for p in prims) // 3, "draws": len(prims)}
    if any(e.startswith("EXT_meshopt") for e in j.get("extensionsUsed", [])):
        size["MB packed"] = round(os.path.getsize(path) / 1e6, 1)
    bad += [f"{k} {v} is over {LIMIT[k]}" for k, v in size.items() if v > LIMIT[k]]
    size |= {"parts": len(data), "steps": len(steps)}
    machine, e = entry(unit)
    if not e:
        return unit, [*bad, 'no machines/<id>/spec.json lists it under "open"'], size
    views = e.get("views", {})
    if not {"0", str(len(steps))} <= set(views) or any(not 0 <= int(k) <= len(steps) for k in views):
        bad.append(f"views in {machine}.json must cover step 0 and step {len(steps)}, no others beyond")
    elif not any(0 < int(k) < len(steps) for k in views):
        bad.append(f"views in {machine}.json lack the open step: the one after which one sees inside")
    near = f"{os.path.dirname(os.path.abspath(path))}/{machine}.near.glb"
    if os.path.exists(near):
        nj = load(near)
        nb = boxes(nj)
        for n in nj["nodes"]:  # lamps, doors and levers stand loose but belong to a group
            group = json.loads(n.get("extras", {}).get("hq", "{}")).get("of")
            if group in nb:
                nb[group] = union([nb[group], nb[n["name"]]])
        lost = [g for g in root["replaces"] if g not in nb]
        bad += [f"replaces {g!r}: {machine}.near.glb has no such group" for g in lost]
        want = [nb[g] for g in root["replaces"] if g in nb and g not in ("cables", "screen")]
        if want:
            a, parts = union(want), boxes(j)
            case = [v for k, v in parts.items() if not k.startswith("cable_")]
            # A lead is left out, or counted where the near group holds it too (the Tube cable of armeval).
            tries = [union(case)] + [union([*case, v]) for k, v in parts.items() if k.startswith("cable_")]
            off, b = min((max(abs(a[m][k] - b[m][k]) * 1000 for m in (0, 1) for k in range(3)), b) for b in tries)
            size["off near mm"] = round(off, 1)
            if off > 4:
                bad.append(f"at step 0 the box differs from the near groups by {off:.0f} mm: {a} / {b}")
    return unit, bad, size


def in_blender(path, what):
    """The faults that check_<what>.py finds, one line each."""
    blender = os.environ.get("BLENDER") or shutil.which("blender")
    if not blender:
        return [f"--{what} needs Blender: put it on PATH or in BLENDER"]
    run = [blender, "-b", "-noaudio", "--python-exit-code", "3", "--python", f"{HERE}/check_{what}.py", "--", path]
    out = subprocess.run(run, capture_output=True, text=True)
    tag = what.upper() + " "
    lines = [x[len(tag) :] for x in out.stdout.splitlines() if x.startswith(tag)]
    if out.returncode or lines[-1:] != ["done"]:
        return [f"check_{what}.py failed: {(out.stdout + out.stderr)[-600:]}"]
    for x in out.stdout.splitlines():
        if x.startswith("GRAZE "):
            print("  ~", x[6:])
    return lines[:-1]


if __name__ == "__main__":
    worst, files = 0, [f for f in sys.argv[1:] if f not in ("--motion", "--table")]
    for f in files:
        u, faults, sizes = check(f)
        for what in ("motion", "table"):
            if f"--{what}" in sys.argv:
                faults += in_blender(f, what)
        print(u, "FAULTS" if faults else "ok", sizes)
        for x in faults:
            print("  -", x)
            worst = 1
    sys.exit(worst)
