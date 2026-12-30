"""HP L1950g monitor on its own, for the hall beside the simatic. The model is the monitor of the dc5800 set, imported, not copied.
Its cords are left out. Desk frame: origin at the middle of the foot, front -Y, millimetres.
"""

import commodore as cbm

from machines.dc5800 import lcd as mon
from machines.dc5800 import model as source
from machines import paint, place
from machines.dc5800.live import LAMPS
from machines.shared.ibm_live import gather

FOOT = (0, -90, 0)  # moves the middle of the foot to the origin


def art(a):
    return source.art(a)


def drop_empty(ob):
    """The picture is as wide as the panel, so the border's side faces have no area; their normals streak the bars above and below."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 0.01], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = False


def build(a, arts):
    m = source.materials(a)
    parts, glass = mon.monitor(m, arts)
    for p in parts:
        if p.name.startswith("panel_edge"):
            drop_empty(p)
    cbm.swatch(parts, arts["swatch"], m["plate"])
    place([*parts, glass], FOOT)
    groups = {"monitor": parts}
    lamp = {"lamp_monitor": LAMPS["lamp_monitor"]}
    return {
        "groups": groups, "controls": gather(groups, lamp, {}), "glass": glass, "ground": paint(m["mon"]), "noao": (), "ao_size": {"monitor": (2048, 2048)},
        "far": lambda: place(mon.far(m["mon"]), FOOT),
    }  # fmt: skip
