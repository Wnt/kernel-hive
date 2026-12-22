"""Machines that open: named parts with motions, written to <machine>.open.glb.

Every part is one glTF node named after `Part.id`. Its `hq` extra (JSON) holds the visible
names and the motions; the root node's `hq` extra holds the step names, the near groups the
file replaces and the loose cables. All lengths there are millimetres in glTF axes (+y up)
inside the parent node, so a player can add them straight to `node.position`.
See docs/lab/HQ-MODELS.md, "Machines that open".
"""

import json
import os
from dataclasses import dataclass, field

import geo
import pipeline as pl

try:
    import bpy
except ImportError:
    bpy = None


def move(step, by, span=(0, 1)):
    """Slide by (x, y, z) mm during `step`; span is the part of the step it takes."""
    return {"step": step, "span": list(span), "move": _up(by)}


def hinge(step, at, axis, deg, span=(0, 1)):
    """Turn about the line through `at` along `axis`, right-hand rule."""
    return {"step": step, "span": list(span), "at": _up(at), "axis": _up(axis), "deg": deg}


def _up(p):
    return [p[0], p[2], -p[1]]


@dataclass
class Part:
    id: str
    fi: str
    en: str
    objs: list
    motions: list = field(default_factory=list)
    parent: str = None
    ao: tuple = None  # size of its AO map; None leaves small parts without one
    mates: tuple = ()  # parts that may shade it; everything else is hidden in its bake
    planar: tuple = ()
    note: str = ""


def end(node, at, out, spread):
    """One end of a loose cable: where it leaves `node`, which way, and the row of wires."""
    return {"node": node, "at": _up(at), "dir": _up(out), "spread": _up(spread)}


def build(kit, a, path, quick=False):
    """kit: parts, steps [(fi, en)], replaces (near groups), cables, root motions, at (mm)."""
    obs = {}
    # bits are small and already flat
    geo.weigh([o for p in kit["parts"] for o in p.objs if not o.name.startswith(("caps", "bits"))])
    for p in kit["parts"]:
        geo.weigh([o for o in p.objs if not o.name.startswith(("caps", "bits"))])  # bits are already flat
        for o in p.objs:
            pl.grain_uv(o)
            pl.order_layers(o)
        obs[p.id] = geo.join(p.objs, p.id)
    if not quick:
        for p in kit["parts"]:
            if not p.ao:
                continue
            for q, o in obs.items():
                o.hide_render = q != p.id and q not in p.mates
            pl.ao_unwrap(obs[p.id], planar=p.planar)
            pl.attach_ao(obs[p.id], pl.bake_ao(obs[p.id], f"{a}/open_{p.id}_ao.png", p.ao))
    root = bpy.data.objects.new("machine", None)
    bpy.context.collection.objects.link(root)
    root.scale = (0.001,) * 3
    root.location = [c / 1000 for c in kit["at"]]
    root["hq"] = json.dumps({
        "steps": [{"fi": f, "en": e} for f, e in kit["steps"]], "replaces": kit["replaces"],
        "cables": kit.get("cables", []), "motions": kit.get("motions", []),
    }, ensure_ascii=False)  # fmt: skip
    for p in kit["parts"]:
        o = obs[p.id]
        o.hide_render = False
        o.parent = obs[p.parent] if p.parent else root
        o["hq"] = json.dumps({"fi": p.fi, "en": p.en, "note": p.note, "motions": p.motions}, ensure_ascii=False)
    count = {k: pl.tris(o) for k, o in obs.items()}
    draws = sum(len({f.material_index for f in o.data.polygons}) for o in obs.values())
    print("[hq] open tris", json.dumps(count), sum(count.values()), "draws", draws, flush=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root, *obs.values()]:
        o.select_set(True)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
        export_extras=True, export_animations=False, export_skins=False, export_morph=False,
        export_lights=False, export_cameras=False, export_image_format="AUTO",
    )  # fmt: skip
