#!/usr/bin/env python3
"""Collect the walkable museum into one folder to pack.

    python3 blender/halls/assemble.py <out-dir> <site-dir> [--hq dir]

out-dir holds cook.py's files; parts that are missing are left out of the tour.
A folder this program made will do too: then only the machines are renewed, so new
models and new ones that come apart are published without computing any light.
A machine with an exact model is swapped here even if it was baked without one:
only the shadow under it then waits for the next bake.
"""

import argparse
import json
import shutil
import struct
import sys
from pathlib import Path

from collection import exact_models, joined, lineup
from phone_model import for_phone as smaller_model
from PIL import Image
from rooms import on_floor, set_years

HERE = Path(__file__).resolve().parent
MACHINES = HERE.parent / "hq/machines"

ERAS = ["1959–1979", "1980–1983", "1984–1989", "1990–1994", "1995–1999", "2000s", "2010s", "2020s"]
SHOWN = ("key", "id", "name", "year", "station")


def webp(source, target, quality, **more):
    if not source.exists():
        shutil.copy(source.with_suffix(".webp"), target)
        return
    if not target.exists() or target.stat().st_mtime < source.stat().st_mtime:
        Image.open(source).convert("RGB").save(target, quality=quality, method=4, **more)


def for_phone(site, name, side, quality, **more):
    """A smaller picture for phones, which would otherwise fetch the whole one and shrink it
    (spa/src/museum/hall/lean.ts: BAKED_SIZE, ATLAS_SIZE). Averaged, as a sharper way would ring at the
    edges of the baked light. The width of the whole one is returned."""
    target = site / "phone" / name
    target.parent.mkdir(exist_ok=True)
    whole = Image.open(site / name)
    if not target.exists() or target.stat().st_mtime < (site / name).stat().st_mtime:
        share = min(1, side / max(whole.size))
        size = [round(length * share) for length in whole.size]
        whole.convert("RGB").resize(size, Image.Resampling.BOX).save(target, quality=quality, method=6, **more)
    return whole.width


def models_for_phones(site, last):
    """Models whose pictures are larger than a phone keeps get a second file, phone/hq/<name>. Their names.
    A model that is as in the last hall keeps the file it had there: remove last/phone/hq to make all anew."""
    small = site / "phone/hq"
    shutil.rmtree(small, ignore_errors=True)
    small.mkdir(parents=True)
    for source in sorted((site / "hq").glob("*.glb")):
        # The far ones are small already, and phones ask for some of them before they have the tour.
        if source.name.endswith(".far.glb"):
            continue
        whole, had = source.read_bytes(), last / "phone/hq" / source.name
        same = had.exists() and (last / "hq" / source.name).read_bytes() == whole
        data = had.read_bytes() if same else smaller_model(whole)
        if data:
            (small / source.name).write_bytes(data)
    return phone_names(site)


def phone_names(site):
    return [f"hq/{path.name}" for path in sorted((site / "phone/hq").glob("*.glb"))]


def openable(hq, model):
    """What of a machine comes apart: the units its page names and whose parts are there."""
    about = MACHINES / model / "spec.json"
    units = json.loads(about.read_text()).get("open", []) if about.exists() else []
    return [
        # Its views are named after steps: closed, open to look inside, all apart.
        {"unit": u["unit"], "name": u["name"], "open": min(int(step) for step in u["views"] if step != "0")}
        for u in units
        if (hq / f"{u['unit']}.open.glb").exists()
    ]


def joined_openable(hq, by_id, joined):
    """The same of a terminal or a printer that stands with a machine, and where it stands."""
    return [
        {**unit, "name": unit["name"] if i or other.get("extra") else by_id[other["model"]]["machine"],
         "joined": other["model"], "pos": other["pos"], "rotY": other["rotY"]}
        for other in joined
        for i, unit in enumerate(openable(hq, other["model"]))
    ]


def without_paths(source, target):
    """Copies a model without what only its maker needs: where the pictures lay on that computer."""
    data = source.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    about, rest = json.loads(data[20 : 20 + size]), data[20 + size :]
    for material in about.get("materials", ()):
        for key in ("sheet_tex", "sheet_flat"):
            material.get("extras", {}).pop(key, None)
    text = json.dumps(about, separators=(",", ":"), ensure_ascii=False).encode()
    text += b" " * (-len(text) % 4)
    if b"/Users/" in text or b"/home/" in text:
        sys.exit(f"{source}: a path of the computer it was made on is still in it")
    head = struct.pack("<4sII", b"glTF", 2, 20 + len(text) + len(rest)) + struct.pack("<I4s", len(text), b"JSON")
    target.write_bytes(head + text + rest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("site", type=Path)
    parser.add_argument("--hq", type=Path)
    args = parser.parse_args()
    Image.MAX_IMAGE_PIXELS = None
    for folder in ("tex", "hq"):
        (args.site / folder).mkdir(parents=True, exist_ok=True)
    webp(args.out / "atlas.png", args.site / "atlas.webp", 90)
    for_phone(args.site, "atlas.webp", 3072, 90)

    models = exact_models(args.hq) if args.hq else {}
    by_id = {model["id"]: model for model in json.loads((args.hq / "manifest.json").read_text())["machines"]} if args.hq else {}
    parts, tex, used_models = [], set(), {}
    for i, label in enumerate(["Entrance hall", *ERAS]):
        name = f"room{i - 1}" if i else "aula"
        if not (args.out / f"{name}.json").exists():
            continue
        spec = json.loads((args.out / f"{name}.json").read_text())
        shutil.copy(args.out / f"{name}.json", args.site)
        shutil.copy(args.out / f"{name}.bin", args.site)
        # Lossy packing shows as squares on plain walls.
        webp(args.out / f"{name}-light.png", args.site / f"{name}-light.webp", 100, lossless=True)
        for patch in spec.get("bare", ()):
            webp((args.out / patch["file"]).with_suffix(".png"), args.site / patch["file"], 100, lossless=True)
        used = {mesh["material"] for mesh in spec["meshes"]}
        tex |= {m["tex"] for key, m in spec["materials"].items() if m["tex"] and key in used}
        machines = [{key: m[key] for key in SHOWN if key in m} for m in spec["machines"]]
        for machine, baked in zip(machines, spec["machines"], strict=True):
            if machine["id"] in models and on_floor(models[machine["id"]]) and not baked.get("floor"):
                if "body" not in baked:
                    sys.exit(f"{name}: {machine['id']} was baked on a table, but its model stands on the floor")
                print(f"{name}: {machine['id']} keeps its old model until it is baked on the floor")
            elif machine["id"] in models:
                machine["hq"] = models[machine["id"]]["id"]
                machine["machine"] = models[machine["id"]]["machine"]
                used_models[machine["hq"]] = models[machine["id"]]
                beside = joined(machine["id"], models[machine["id"]], alone=not i)
                if beside:
                    machine["with"] = [{key: other[key] for key in other if key not in ("stations", "extra", "alone")} for other in beside]
                    used_models |= {other["model"]: by_id[other["model"]] for other in machine["with"]}
                units = openable(args.hq, machine["hq"])
                units += joined_openable(args.hq, by_id, beside)
                if units:
                    machine["open"] = units
        parts.append({"file": name, "label": label, "color": spec["materials"].get("era", {}).get("color"),
                      "place": spec["place"], "walk": spec["walk"],
                      "machines": machines,
                      "lightWidth": for_phone(args.site, f"{name}-light.webp", 2048, 100, lossless=True)})
    if moved := set_years([part["machines"] for part in parts], lineup()):
        sys.exit("these belong in another room by now, cook the rooms again:\n" + "\n".join(
            f"  {station}: baked {baked}, now {year}" for station, baked, year in moved))
    for name in tex:
        shutil.copy(HERE / "tex" / name, args.site / "tex")
    for name, model in used_models.items():
        for kind in ("near", "far"):
            without_paths(args.hq / model[kind], args.site / "hq" / f"{name}.{kind}.glb")
    for unit in {u["unit"] for part in parts for m in part["machines"] for u in m.get("open", ())}:
        without_paths(args.hq / f"{unit}.open.glb", args.site / "hq" / f"{unit}.open.glb")
    # phone: the files that have a smaller one in phone/ (spa/src/museum/hall/files.ts).
    (args.site / "tour.json").write_text(json.dumps({"parts": parts, "phone": models_for_phones(args.site, args.out)}))
    total = sum(f.stat().st_size for f in args.site.rglob("*") if f.is_file())
    print(len(parts), "parts,", len(used_models), "exact models,", round(total / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
