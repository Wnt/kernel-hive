"""Nokia 9300 communicator (type RAE-6, 2005) for the station nokia9300: the phone open on the desk with its wide inner screen
lit and the QWERTY keyboard in front, and its charger plugged in. All sizes and their sources: nokia9300.sources.md.

MEASURED   132 x 51 x 21 mm closed (user's guide, page 106).

It is made in the frame of the closed phone (nokia9300_layout.py) and the lid is then swung open about the hinge axis.
How it opens (group "phone"):
  panel_lid      the clamshell half: hinge axis along x at y = 0, z = 12; 155 degrees between shut and the pose on the desk.
                 near.glb stands open, so in the --case file the panel's travel SHUTS the phone.
  panel_battery  the battery cover underneath: press the release button, slide 6 mm towards the hinge side, then take it off
                 downwards (order 1). In the --case file it travels aside so that the well can be seen from below.
The empty battery well is bay "battery".
"""

import sys

import geo
import pipeline as pl
from commodore import swatch
from machines import nokia9300_art as prints
from machines import nokia9300_body as body
from machines import nokia9300_charger as charger
from machines import nokia9300_layout as lay
from machines import paint, place

OPEN = 155.0
TOE_Y, LUG_Y = -44.0, -2.6  # where the end blocks of the foot rails touch the desk
LEAN = geo.math.degrees(geo.math.asin((body.LUG - body.TOE) / (LUG_Y - TOE_Y)))  # the taller blocks at the hinge tip the phone forward
AT = (12, 2, 0)


def pose(parts):
    """From the frame of the phone to the desk."""
    for p in parts:
        geo.move(p, (0, 0, body.TOE), (LEAN, 0, 0), (0, TOE_Y, 0))
    return place(parts, AT)


def pose_at(p):
    t = geo.math.radians(LEAN)
    y, z = p[1] - TOE_Y, p[2]
    return AT[0] + p[0], AT[1] + TOE_Y + y * geo.math.cos(t) - z * geo.math.sin(t), AT[2] + body.TOE + y * geo.math.sin(t) + z * geo.math.cos(t)


CHARGER, TURN = (-122, 62, 0), 14.0


def art(a):
    return prints.artwork(a)


def materials(a):
    bits = f"{a}/nokia9300_bits.png"
    m = {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()}
    m |= {
        "skin": pl.material("skin", "#ffffff", 0.42, 0.45, tex=f"{a}/nokia9300_skin.jpg"),
        "bits": pl.material("bits", "#ffffff", 0.5, tex=bits),
        "lcd": pl.material("lcd", "#8a8a8a", 0.12, tex=bits),
        "chrome": pl.material("chrome", "#d9d9d6", 0.16, 1.0),
        "satin": pl.material("satin", "#a6a6a3", 0.46, 0.75),
        "gloss": pl.material("gloss", "#101012", 0.18),
        "screen": pl.material("screen", "#14161a", 0.14),
        "edge": pl.material("edge", "#0b0b0d", 0.14),
    }
    # gloss of the clear window plate against the satin paint
    nt = m["skin"].node_tree
    t, sep, uv = (nt.nodes.new("ShaderNode" + k) for k in ("TexImage", "SeparateColor", "UVMap"))
    t.image, uv.uv_map = pl.image(f"{a}/nokia9300_rough.png", True), "art"
    p = nt.nodes["Principled BSDF"].inputs
    nt.links.new(uv.outputs[0], t.inputs[0])
    nt.links.new(t.outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs["Green"], p["Roughness"])
    # the outer display glows
    nt = m["lcd"].node_tree
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    p = nt.nodes["Principled BSDF"].inputs
    nt.links.new(tex.outputs["Color"], p["Emission Color"])
    p["Emission Strength"].default_value = 0.6
    return m


def swing(parts):
    for p in parts:
        geo.move(p, (0, 0, 0), (-OPEN, 0, 0), (0, 0, lay.PART))
    return parts


PRESS = {"key_joy": 0.3, "cover_power": 0.3, "cover_nav": 0.3}  # mm; the rest go down by 0.5, all ESTIMATE
TILT = {"key_joy": 6.0, "cover_nav": 2.5}  # degrees towards the side that is pressed


def controls(lid, stay):
    """The keys, each a node of its own under "keys", "command_keys" or "cover_keys". `press` is the way a key goes down."""
    out = {}
    for obs, turn in ((stay, LEAN), (lid, LEAN - OPEN)):
        r = geo.Matrix.Rotation(geo.math.radians(turn), 3, "X")
        for o in obs:
            if name := o.pop("control", None):
                out.setdefault(name, (r, []))[1].append(o)
    kit = {}
    for name, (r, obs) in out.items():
        co = [r.transposed() @ v.co for o in obs for v in o.data.vertices]
        lo, hi = ([f(c[i] for c in co) for i in range(3)] for f in (min, max))
        up = -1 if name.startswith("key_cba") else 1  # these look out of the inner face of the lid
        at = r @ geo.Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] if name in TILT or up < 0 else hi[2]))
        kit[name] = d = {"of": "phone", "parts": obs, "at": tuple(at)}
        if name != "screen_outer":
            d["under"] = "command_keys" if up < 0 else "keys" if name.startswith("key_") else "cover_keys"
            d["press"] = tuple(r @ geo.Vector((0, 0, -up * PRESS.get(name, 0.5))))
            if name in TILT:
                x, y, z = (r @ geo.Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
                # the cover reads with its ear end, +x, up
                side = {"up": y, "down": -y, "left": -x, "right": x} if name == "key_joy" else {"up": x, "down": -x, "left": y, "right": -y}
                d["tilt"] = {n: (tuple(z.cross(v)), TILT[name]) for n, v in side.items()}
    return kit


def far_parts(m):
    k = m["skin"]

    def slab(prof):
        return geo.loft("f", [body.ring(i, z, 2, 2) for i, z in prof], k)

    top = body.cuts(slab(((0.1, 12.0), (0, 17.5), (3, 21))), (-33, 0, 33), (lay.CY,))
    for v in top.data.vertices:
        if v.co.z > 14:
            v.co.z = (lay.seam if v.co.z < 19 else lay.crown)(v.co.x, v.co.y)
    (gx, gy), (hw, hh) = lay.GLASS, lay.HOLE
    geo.cut(top, [geo.box("c", (hw, hh, 3), (gx, gy, 10.1), None, 0)])  # the real glass lies in this hole
    return [slab(((2.5, 0.3), (0, 4), (0, 11.9)))], [top]


def build(a, arts):
    case = "--case" in sys.argv
    m = materials(a)
    lid, glass = body.lid(m, arts, case)
    stay, door = body.base(m, arts)
    swing([*lid, *([glass] if glass else [])])
    if case:
        next(p for p in lid if p.name.startswith("screen")).name = "inner_glass"
    if not glass:
        glass = geo.face("screen", [(0, -20, 9.0), (0.1, -20, 9.0), (0, -20.1, 9.0)], (0, 0, 1), m["screen"])
    for g in (lid, stay, door, [glass]):
        pose(g)
    keys = controls(lid, stay)
    box = place(charger.body(m, arts), CHARGER, TURN)
    jack = pose_at((-65.7, *body.JACK))
    end, start = charger.plug(m, jack)
    out = geo.Vector((5.0, -20.0, charger.WIDE / 2))
    out.rotate(geo.Matrix.Rotation(geo.math.radians(TURN), 3, "Z"))
    relief = [out[i] + CHARGER[i] for i in range(3)]
    wires = [*end, *charger.lead(m, start, relief, (-92, 24))]
    for g in (lid, stay, door, box, wires):
        swatch(g, arts["swatch"], m["bits"])

    def far():
        low, high = far_parts(m)
        case_ = [geo.loft("f", [[geo.Vector((q, u, v)) for u, v in geo.rrect(hi - lo, w, 2, 1, (lo + hi) / 2, charger.WIDE / 2)] for q, lo, hi, w in ((-5.6, 0, 70, 26), (9, 1, 70, 26.6), (27, 9, 68.5, 21))], m["soft"]),
                 geo.box("f", (18, 34, 17), (-14, 37, 5), m["soft"], 0),
                 *(geo.cylinder("f", r, a, b, "y", m["soft"], (5, charger.WIDE / 2), 6) for r, a, b in ((6.0, -8, 1), (3.6, -20, -8))),
                 *(geo.cylinder("f", 2.2, -42, -23, "x", m["soft"], (y, charger.WIDE / 2), 5) for y in (27.5, 46.5))]
        r = body.lay.PODS
        pods = [body.turned("f", [r[p][0], r[p][-2], r[q][1], r[q][-1]], 0, lay.PART, m["skin"], 8) for p, q in (("right_in", "right_out"), ("left_out", "left_in"))]
        turn = [2 * geo.math.pi * i / 10 for i in range(12)]  # a little past the start, to close it
        coil = [geo.tube("f", [(-92 + 25 * geo.math.cos(t), 24 + (12 - 4 * abs(geo.math.sin(t)) ** 3) * geo.math.sin(t), 5.2) for t in turn], 5.0, m["soft"], 6, 2)]
        x0, y0, z0 = start
        coil.append(geo.tube("f", [jack, (x0, y0, z0)], 3.4, m["soft"], 6, 1))
        coil.append(geo.tube("f", [(x0, y0, z0), (x0 - 16, y0 + 3, 2.2), (x0 - 26, y0 + 14, 1.6), (-72, 30, 1.8)], 1.5, m["soft"], 4, 2))
        coil.append(geo.tube("f", [(-70, 21, 3), ((relief[0] - 66) / 2 + 9, relief[1] - 12, 5), (relief[0] + 2, relief[1] - 9, 10), tuple(relief)], 1.6, m["soft"], 4, 2))
        return [*pose([*low, *swing(high), *pods]), *place(case_, CHARGER, TURN), *coil]

    hinge = pose_at((0, 0, lay.PART))
    x, y, z = pose_at((0, -23.2, 0))  # the middle of the well
    w0, w1 = lay.WELL
    return {
        "groups": {"phone": stay, "charger": box, "cables": wires},
        "far_cables": True,
        "glass": glass,
        "controls": keys,
        "ground": paint(m["band"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"phone": (2048, 2048), "charger": (512, 512)},
        "panels": {
            "panel_lid": {"of": "phone", "parts": lid, "pivot": hinge, "axis": (1, 0, 0), "deg": OPEN, "order": 1},
            "panel_battery": {"of": "phone", "parts": door, "pivot": (x, y, z), "move": (0, 90, 0), "order": 1},
        },
        "bays": {"battery": ((x + w0 + 4.2, y - 19.8, z + 2.4), (x + w1 - 0.5, y + 19.8, z + 6.4))},
    }


from machines.nokia9300_open import open_art, open_kit  # noqa: E402,F401
