"""Build one HQ machine: blender -b --python blender/hq/build.py -- <machine> <outdir>

Writes <outdir>/<machine>.near.glb and .far.glb, uncompressed. `--quick` skips the bakes and
the far version; `--case` writes only <machine>.case.glb, to check that the case opens; `--open`
only <machine>.open.glb, the named parts of a machine that comes apart (openable.py).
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


def art_stage(name, a):
    art.grain(a)
    mac = importlib.import_module("machines." + name)
    made = mac.art(a) | (mac.open_art(a) if hasattr(mac, "open_art") else {})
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
    mac = importlib.import_module("machines." + name)
    if "--open" in sys.argv:
        openable.build(mac.open_kit(a, arts), a, f"{out}/{name}.open.glb", quick)
        print(f"[hq] done {time.time() - t0:.1f}s", flush=True)
        return
    kit = mac.build(a, arts)
    print(f"[hq] modelled {time.time() - t0:.1f}s", flush=True)
    groups = []
    doors = kit.get("panels", {})  # what opens: see panels.py
    controls = kit.get("controls", {})  # what one can press: see panels.py
    panels.check_bays(kit)
    tube = [p for parts in [*kit["groups"].values(), *(d["parts"] for d in doors.values())] for p in parts if p.name.startswith("tube_edge")]
    if tube:  # unlit border of a picture tube, the same surface as the picture
        light = geo.light_tube(kit["glass"])  # the far version's own
        if not light:
            light = [kit["glass"], tube[0].copy()]
            light[1].data = tube[0].data.copy()
            bpy.context.collection.objects.link(light[1])
        geo.one_surface([kit["glass"], *tube, *light])
        for o in light:
            if o is not kit["glass"]:
                bpy.context.collection.objects.unlink(o)
    for gname, parts in kit["groups"].items():
        parts = panels.tag(parts, doors, gname)
        panels.tag_controls(controls, gname)
        geo.weigh([p for p in parts if len(p.data.polygons) > 1 and not p.name.startswith(("caps", "tube_edge"))])
        for p in parts:
            pl.grain_uv(p)
            pl.order_layers(p)
        if os.environ.get("HQ_STATS"):
            n = {}
            for p in parts:
                n[p.name.split(".")[0]] = n.get(p.name.split(".")[0], 0) + pl.tris(p)
            print("[hq]", gname, sorted(n.items(), key=lambda q: -q[1])[:14])
        groups.append(geo.join(parts, gname))
    pages = kit.get("pages", [])  # paper that shows what the station prints; far_extra makes the far version's own
    glass = [*([kit["glass"]] if kit.get("glass") else []), *pages]  # a server or cabinet without a screen has none
    for o in glass:
        pl.order_layers(o, ("art",))  # its picture UV must be TEXCOORD_0
    floor = geo.box("floor", (4000, 4000, 2), (0, 0, -2.2), None, 0)
    if not quick:
        opening = {d["of"] for d in controls.values() if "open" in d}

        def shade(ob, state=""):
            draft = int(os.environ.get("HQ_DRAFT", "1"))
            size = [n // draft for n in kit.get("ao_size", {}).get(ob.name, (1024, 1024))]
            for o in groups:  # plugs must not black out the sockets: one may look at them unplugged
                o.hide_render = o.name == "cables" and o is not ob
            return pl.bake_ao(ob, f"{a}/{ob.name}_ao{state}.png", size, floor=floor, under=kit.get("under", 40))

        baked = [ob for ob in groups if ob.name not in kit.get("noao", ())]
        for ob in baked:
            pl.ao_unwrap(ob, planar=kit.get("planar", {}).get(ob.name, ()))
        # Under a file name of its own: an image takes its pixels from its file, and the second bake would replace them.
        closed = {ob.name: shade(ob, "_shut") for ob in baked if ob.name in opening}
        shut = panels.apart(groups, controls)
        for ob in baked:
            img = shade(ob)
            if ob.name in closed:
                panels.blend(img, closed[ob.name])
            pl.attach_ao(ob, img)
            print(f"[hq] ao {ob.name} {time.time() - t0:.1f}s", flush=True)
        shut()
    for o in groups:
        o.hide_render = False
    count = {o.name: pl.tris(o) for o in [*groups, *glass]}
    print("[hq] tris", json.dumps(count), sum(count.values()))
    bpy.data.objects.remove(floor)
    if case:
        return pl.export([*panels.separate(groups, doors), *glass], f"{out}/{name}.case.glb", panels.bays(kit))
    loose = panels.loosen(groups, controls) if controls else []
    pl.export([*groups, *loose, *glass], f"{out}/{name}.near.glb")
    if not quick:
        far = geo.join(kit["far"](), "far")
        extra = kit["far_extra"]() if "far_extra" in kit else []  # parts with a sheet of their own: exported as they are
        root = bpy.data.objects["machine"]
        for o in [o for o in loose if o.type == "EMPTY"]:
            loose.remove(o)
            bpy.data.objects.remove(o)
        groups += loose
        for o in [*groups, *glass]:  # back to millimetres for the bake
            o.parent = None
        bpy.data.objects.remove(root)
        for o in groups:  # leads the far version does not have must not shade it, nor leave their picture on it
            o.hide_render = o.name == "cables" and not kit.get("far_cables")
        highs = [o for o in [*groups, *glass] if not o.hide_render]
        for o in extra:
            o.hide_render = True
        far.hide_viewport = True  # tint_ground looks for the paint behind a print: the shell may lie in the same plane
        pl.flat_colour(highs, kit["ground"])
        far.hide_viewport = False
        pl.bake_far(highs, far, a, **({"size": kit["far_size"]} if "far_size" in kit else {}))
        print(f"[hq] far {pl.tris(far)} tris {time.time() - t0:.1f}s", flush=True)
        for o in groups:
            bpy.data.objects.remove(o)
        for o in extra:
            o.hide_render = False
            pl.order_layers(o, ("art",))
        if tube:
            for o in light:
                if o is not kit["glass"]:
                    bpy.context.collection.objects.link(o)
                    pl.order_layers(o, ("art",))
            if light[0] is not kit["glass"]:  # takes over its name, which the scene looks for
                called = kit["glass"].name
                bpy.data.objects.remove(kit["glass"])
                light[0].name = light[0].data.name = called
            glass = light
        pl.export([far, *extra, *(o for o in glass if o not in pages)], f"{out}/{name}.far.glb")
    print(f"[hq] done {time.time() - t0:.1f}s", flush=True)


if "--art" in sys.argv:
    art_stage(*sys.argv[sys.argv.index("--art") + 1 :][:2])
elif bpy:
    main()
