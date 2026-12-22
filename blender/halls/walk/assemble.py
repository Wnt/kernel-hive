#!/usr/bin/env python3
"""Collect the walkable museum into one folder to serve or publish.

    python3 blender/halls/walk/assemble.py <out-dir> <site-dir> [--hq dir]

out-dir holds cook.py's files; parts that are missing are left out of the tour.
A machine with an exact model is swapped here even if it was baked without one:
only the shadow under it then waits for the next bake.
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from collection import exact_models  # noqa: E402

ERAS = ["1960s–70s", "1980–1983", "1984–1989", "1990–1994", "1995–1999", "2000s", "2010s", "2020s"]
SHOWN = ("key", "id", "name", "year")


def webp(source, target, quality, **more):
    if not target.exists() or target.stat().st_mtime < source.stat().st_mtime:
        Image.open(source).convert("RGB").save(target, quality=quality, method=4, **more)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("site", type=Path)
    parser.add_argument("--hq", type=Path)
    args = parser.parse_args()
    Image.MAX_IMAGE_PIXELS = None
    for folder in ("tex", "hq"):
        (args.site / folder).mkdir(parents=True, exist_ok=True)
    for file in HERE.iterdir():
        if file.suffix in (".js", ".html"):  # not check.mjs
            shutil.copy(file, args.site)
    webp(args.out / "atlas.png", args.site / "atlas.webp", 90)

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
        used = {mesh["material"] for mesh in spec["meshes"]}
        tex |= {m["tex"] for key, m in spec["materials"].items() if m["tex"] and key in used}
        machines = [{key: m[key] for key in SHOWN} for m in spec["machines"]]
        for machine in machines:
            if machine["id"] in models:
                machine["hq"] = models[machine["id"]]["id"]
                machine["machine"] = models[machine["id"]]["machine"]
                used_models[machine["hq"]] = models[machine["id"]]
                if "with" in models[machine["id"]]:
                    machine["with"] = models[machine["id"]]["with"]
                    used_models |= {other["model"]: by_id[other["model"]] for other in machine["with"]}
        parts.append({"file": name, "label": label, "color": spec["materials"].get("era", {}).get("color"),
                      "place": spec["place"], "walk": spec["walk"],
                      "machines": machines})
    (args.site / "tour.json").write_text(json.dumps({"parts": parts}))
    for name in tex:
        shutil.copy(HERE.parent / "tex" / name, args.site / "tex")
    for name, model in used_models.items():
        for kind in ("near", "far"):
            shutil.copy(args.hq / model[kind], args.site / "hq" / f"{name}.{kind}.glb")
        shutil.copy(HERE.parents[2] / model["screen"], args.site / "hq" / f"{name}.screen.webp")
    total = sum(f.stat().st_size for f in args.site.rglob("*") if f.is_file())
    print(len(parts), "parts,", len(used_models), "exact models,", round(total / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
