"""Build one HQ machine: blender -b --python blender/hq/build.py -- <machine> <outdir>

Writes <outdir>/<machine>.near.glb and .far.glb, uncompressed. `--quick` skips the bakes and
the far version; `--open` writes <machine>.open.glb, the parts of a machine that comes apart;
`--case` writes only <machine>.case.glb, to check that the case opens.
See docs/lab/HQ-MODELS.md for the method. <machine> is a file in machines/.

Pillow's FreeType clashes with Blender's, so artwork is drawn by the system
Python first: this file re-runs itself there as `build.py --art <machine> <dir>`.
"""

import importlib
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import art
import geo
import openable
import panels
import pipeline as pl

try:
    import bpy
except ImportError:
    bpy = None

# machines that come apart -> (module, function returning the parts), built with --open
OPENS = {"c64": ("c64_inside", "c64_open"), "indy": ("indy_inside", "indy_open")}


def art_stage(name, a):
    art.grain(a)
    made = importlib.import_module("machines." + name).art(a)
    if name in OPENS:
        mod, fn = OPENS[name]
        made |= getattr(importlib.import_module(mod), fn + "_art")(a)
    with open(f"{a}/art.json", "w") as f:
        json.dump(made, f)


def main():
    name, out = sys.argv[sys.argv.index("--") + 1 :][:2]
    case = "--case" in sys.argv  # <machine>.case.glb: panels as nodes, fill_ parts gone, no bakes
    quick = case or "--quick" in sys.argv  # skip AO/far for shape checks
    os.makedirs(f"{out}/{name}-art", exist_ok=True)
    a = os.path.abspath(f"{out}/{name}-art")
    t0 = time.time()
    subprocess.run([os.environ.get("HQ_PYTHON", "python3"), os.path.abspath(__file__), "--art", name, a], check=True)
    with open(f"{a}/art.json") as f:
        arts = json.load(f)
    pl.reset()
    if "--open" in sys.argv:
        mod, fn = OPENS[name]
        openable.build(getattr(importlib.import_module(mod), fn)(a, arts), a, f"{out}/{name}.open.glb", quick)
        print(f"[hq] done {time.time() - t0:.1f}s", flush=True)
        return
    kit = importlib.import_module("machines." + name).build(a, arts)
    print(f"[hq] modelled {time.time() - t0:.1f}s", flush=True)
    groups = []
    doors = kit.get("panels", {})  # what opens: see panels.py
    panels.check_bays(kit)
    for gname, parts in kit["groups"].items():
        parts = panels.tag(parts, doors, gname)
        geo.weigh([p for p in parts if len(p.data.polygons) > 1 and not p.name.startswith("caps")])
        for p in parts:
            pl.grain_uv(p)
            pl.order_layers(p)
        if os.environ.get("HQ_STATS"):
            n = {}
            for p in parts:
                n[p.name.split(".")[0]] = n.get(p.name.split(".")[0], 0) + pl.tris(p)
            print("[hq]", gname, sorted(n.items(), key=lambda q: -q[1])[:14])
        groups.append(geo.join(parts, gname))
    glass = kit["glass"]
    pl.order_layers(glass, ("art",))  # its picture UV must be TEXCOORD_0
    floor = geo.box("floor", (4000, 4000, 2), (0, 0, -2.2), None, 0)
    if not quick:
        for ob in groups:
            if ob.name in kit.get("noao", ()):
                continue
            pl.ao_unwrap(ob, planar=kit.get("planar", {}).get(ob.name, ()))
            draft = int(os.environ.get("HQ_DRAFT", "1"))
            size = [n // draft for n in kit.get("ao_size", {}).get(ob.name, (1024, 1024))]
            img = pl.bake_ao(ob, f"{a}/{ob.name}_ao.png", size)
            pl.attach_ao(ob, img)
            print(f"[hq] ao {ob.name} {time.time() - t0:.1f}s", flush=True)
    count = {o.name: pl.tris(o) for o in [*groups, glass]}
    print("[hq] tris", json.dumps(count), sum(count.values()))
    bpy.data.objects.remove(floor)
    if case:
        return pl.export([*panels.separate(groups, doors), glass], f"{out}/{name}.case.glb", panels.bays(kit))
    pl.export([*groups, glass], f"{out}/{name}.near.glb")
    if not quick:
        far = geo.join(kit["far"](), "far")
        root = bpy.data.objects["machine"]
        for o in [*groups, glass]:  # back to millimetres for the bake
            o.parent = None
        bpy.data.objects.remove(root)
        pl.flat_colour([*groups, glass], kit["ground"])
        pl.bake_far([*groups, glass], far, a)
        print(f"[hq] far {pl.tris(far)} tris {time.time() - t0:.1f}s", flush=True)
        for o in groups:
            bpy.data.objects.remove(o)
        pl.export([far, glass], f"{out}/{name}.far.glb")
    print(f"[hq] done {time.time() - t0:.1f}s", flush=True)


if "--art" in sys.argv:
    art_stage(*sys.argv[sys.argv.index("--art") + 1 :][:2])
elif bpy:
    main()
