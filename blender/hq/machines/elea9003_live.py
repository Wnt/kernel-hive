"""What works on the ELEA 9003: the lamps of the upright panel, one node each, and the glass door of the tape unit
(docs/lab/HQ-LIVE-PARTS.md). Sources: elea9003.sources.md, "Lamps and door that work".

A lamp is named lamp_<field>_<n>; n runs from 1 in reading order, row by row from the left, over the caps the field has."""

import math

import geo
from machines import elea9003_layout as lay
from machines import elea9003_tape as tape
from machines.apple_live import lamp, middle

LIT = "#f69457"  # middle colour of the largest lit caps in domus-2
CAP = {"k": 9.0, "d": 9.0, "y": 9.0, "w": 7.5}  # height of a cap; w are the opaque white push buttons, the others lamps
FACE, CORNERS = 7.2, 12
# field: first column, first row, columns, rows
FIELDS = {
    "mem": (0, 1, 6, 6), "tempi": (7, 1, 9, 6), "errori": (17, 1, 4, 6), "varie": (22, 1, 2, 6), "tel": (25, 1, 1, 6),
    "caratteri": (0, 8, 8, 9), "registri": (9, 8, 15, 9), "tel_fol": (25, 8, 1, 9),
    "nastri": (27, 1, 13, 4), "verde": (27, 6, 13, 5), "ciano": (27, 12, 13, 5), "grigio": (18, 18, 8, 7), "p": (18, 25, 8, 1),
    "lime": (27, 18, 13, 8), "alim": (0, 27, 40, 4),
}  # fmt: skip
OPEN = -105  # degrees, as in elea9003_open.py: ESTIMATE


def names():
    """{(column, row): name of the lamp there}"""
    caps = sorted((r, c) for (c, r), (_, kind) in lay.buttons().items() if kind != "w")
    out = {}
    for field, (c0, r0, nc, nr) in FIELDS.items():
        own = [(c, r) for r, c in caps if c0 <= c < c0 + nc and r0 <= r < r0 + nr]
        out |= {at: f"lamp_{field}_{i}" for i, at in enumerate(own, 1)}
    if len(out) != len(caps):
        raise ValueError(f"{len(caps) - len(out)} lamps in no field")
    return out


def lenses(m, uv):
    """{name: the face of its cap}, in the plane of the tiles like round_caps(); the cap's side stays in the common mesh."""
    out = {}
    turn = [2 * math.pi * (i + 0.5) / CORNERS for i in range(CORNERS)]
    kinds = lay.buttons()
    for (c, r), name in names().items():
        x, v = lay.tile(c, r)
        bm = geo.bmesh.new()
        layer = bm.loops.layers.uv.new("art")
        rad = FACE - 0.25
        f = bm.faces.new([bm.verts.new((x + rad * math.cos(t), v + rad * math.sin(t), CAP[kinds[c, r][1]])) for t in turn])
        for lp, t in zip(f.loops, turn, strict=True):
            lp[layer].uv = uv(x + FACE * math.cos(t), v + FACE * math.sin(t))
        out[name] = geo._link("caps_lens", bm, m["panel"])
    return out


def controls(lamps, door):
    """Everything placed already. `door` are the parts of the glass door with its pane."""
    out = {name: lamp("caps", [ob], LIT) for name, ob in lamps.items()}
    hinge = tuple(a + b for a, b in zip(tape.at(-tape.G, tape.F, middle(door)[2]), (*lay.SHIFT[:2], 0), strict=True))
    out["door_tape"] = {
        "of": "tape", "parts": door, "at": hinge, "name": "Glass door of the tape unit",
        "open": {"axis": (0, 0, 1), "deg": OPEN, "time": 1.0},
    }  # fmt: skip
    return out


def dark(bpy):
    """For the far version, after the near one is out: its picture takes the drawn faces behind the lenses, and the deck
    without the pane, which the far version has as glass of its own."""
    for ob in bpy.data.objects:
        if ob.name.startswith("lamp_"):
            ob.data.clear_geometry()
    me = bpy.data.objects["door_tape"].data
    bm = geo.bmesh.new()
    bm.from_mesh(me)
    glass = [f for f in bm.faces if me.materials[f.material_index].name.startswith("el_clear")]
    geo.bmesh.ops.delete(bm, geom=glass, context="FACES")
    bm.to_mesh(me)
    bm.free()
