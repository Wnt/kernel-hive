"""GRAPHIC-2 console, what the user has in front of him: tube plate, name strip, keyboard, push buttons, light pen."""

import math

import geo
import keyboard as kb
from machines.graphic2 import art as print_art
from machines.graphic2 import layout as lay
from machines.pdp7.front import printed, slab, stick, turned

CORNER = (218.0, -288.0, lay.TABLE + 8.0)  # where the pen's cord leaves the table for the edge of the tube plate
LIT = "#ffd587"  # ESTIMATE: a small incandescent bulb behind the cap


def on_plate(obs):
    """From the plate's own frame (upright, its face at y = 0) into place."""
    return [geo.move(ob, lay.PC, (-lay.TILT, 0, 0)) for ob in obs]


def circle(r, y, n=72):
    return [geo.Vector((r * math.cos(t), y, r * math.sin(t))) for t in (2 * math.pi * i / n for i in range(n))]


def tube(m, n=14):
    """(border and rim, screen) of the round tube."""
    d = 2 * lay.TUBE + 10
    screen, edge = geo.crt_face(d, d, lay.RADIUS, lay.APEX, 0, lay.RASTER, m["screen"], m["tube"], n, corner=6)
    return edge, screen


def plate(m):
    """Tube plate with everything on it, and the lit picture."""
    w, h, t = lay.PLATE
    ob = slab("tube_plate", -w / 2, w / 2, 0, t, -h / 2, h / 2, m["g2_plate"], 1.0, 2)
    geo.cut(ob, [geo.cylinder("hole", lay.TUBE + 2, -10, t + 10, "y", None, (0, 0), 72)])
    r = lay.TUBE
    rim = geo.loft("rim", [circle(r + 2, 1.0), circle(r, 1.4), circle(r, 27)], m["p7_black"], False, False)
    edge, screen = tube(m)
    out = [ob, rim, edge]
    sx, sz = lay.SCREWS
    for s in (-1, 1):  # round heads without a slot
        out.append(turned("screw", [(7.5, 0), (7.5, -3.4), (6.6, -4.6)], m["p7_chrome"], s * sx, sz, 20))
    kx, kz = lay.KNOB
    out.append(turned("knob", [(10.6, 0), (10.6, -3), (9.6, -4), (9.2, -25), (8.4, -26)], m["p7_chrome"], kx, kz, 28))
    out.append(turned("knob_cap", [(7.8, -25.8), (7.8, -26.6), (7.0, -27)], m["p7_black"], kx, kz, 24))
    out = on_plate(out)
    on_plate([screen])
    out.append(brow(m))
    return out, screen


def brow(m):
    """The dark sheet over the tube plate, with the oval hole."""
    x, y, (hx, hz, w, h) = lay.IN / 2 - 1, lay.BROW["y"], lay.BROW["hole"]
    ob = slab("brow", -x, x, y, y + 2, lay.BROW["z0"], lay.RECESS1 + 2, m["g2_charcoal"])
    oval = geo.prism("oval", geo.rrect(w, h, w / 2 - 0.01, 8, hx, hz), "y", y - 6, y + 8, None)
    geo.cut(ob, [oval])
    return ob


def on_face(x, z, off):
    """A point `off` in front of the tube plate, z along the plate from its middle."""
    a = math.radians(lay.TILT)
    return (x, lay.PC[1] + z * math.sin(a) - off * math.cos(a), lay.PC[2] + z * math.cos(a) + off * math.sin(a))


def strip(m, arts):
    x, y = lay.IN / 2 - 0.5, lay.FACE - 2
    ob = slab("strip", -x, x, y, y + 14, lay.RECESS1 + 0.5, lay.STRIP1 + 0.8, m["p7_white"], 0.6, 1)
    return [printed(ob, m["print"], arts["strip"], -x, x, lay.RECESS1 + 0.5, lay.STRIP1 - 0.5)]


def wedge(name, b, m):
    """Low case with a sloping top."""
    y, z, h = b["y"], lay.TABLE, 3.0
    prof = [(y, z + h), (y + b["d"], z + h), (y + b["d"], z + b["rear"]), (y, z + b["front"])]
    out = [geo.prism(name, prof, "x", b["x"] - b["w"] / 2, b["x"] + b["w"] / 2, m["g2_case"], 2.5, 2)]
    for sx in (-1, 1):
        for q in (16, b["d"] - 16):
            out.append(
                geo.cylinder("foot", 7, z, z + h + 1, "z", m["p7_rubber"], (b["x"] + sx * (b["w"] / 2 - 18), y + q), 12)
            )
    return out


def on_slope(b, obs):
    """From a flat frame with its origin at the middle of the front edge of the top."""
    return [geo.move(ob, (b["x"], b["y"], lay.TABLE + b["front"]), (lay.slope(b), 0, 0)) for ob in obs]


def typing(m, arts):
    b = lay.KEYS
    out = wedge("key_case", b, m)
    run = b["d"] / math.cos(math.radians(lay.slope(b)))
    y0 = (run - lay.KH) / 2
    keys = print_art.keys()
    kb.assign(keys, arts["caps"])
    caps = kb.caps(
        "caps", keys, {"a": m["caps"]}, arts["caps"]["white"], print_art.TOP, 10.0, plain=True, sculpt={2: (0.0, 0)}
    )
    geo.move(caps, (-lay.KW / 2, y0 + lay.KH, 1.2))
    well = slab("key_well", -lay.KW / 2 - 4, lay.KW / 2 + 4, y0 - 4, y0 + lay.KH + 4, -0.5, 0.5, m["p7_void"], 0)
    return out + on_slope(b, [well, caps])


def lamps(m, arts):
    """Eight push buttons in a row; the program lights each one. Returns (parts, controls)."""
    b = lay.BOX
    out, controls = wedge("button_box", b, m), {}
    y = b["d"] / 2 + 7
    for i in range(8):
        x = (i - 3.5) * lay.PITCH
        q = lay.BUTTON
        loops = [
            geo.xy(geo.rrect(q - d, q - d, r, 2, x, y), z)
            for d, r, z in ((0, 2.0, 0.5), (0, 2.0, 6.0), (1.0, 1.8, 6.9), (3.0, 1.2, 7.2))
        ]
        cap = geo.loft("button", loops, m["g2_button"], False, True)
        ring = slab(
            "button_seat", x - q / 2 - 2, x + q / 2 + 2, y - q / 2 - 2, y + q / 2 + 2, -0.5, 1.2, m["p7_black"], 0.5, 1
        )
        mark = geo.decal(
            "figure", 6, 6, (x, y - q / 2 - 8.5, 0.12), (1, 0, 0), (0, 1, 0), m["print"], arts[f"figure_{i}"]
        )
        cap, ring, mark = on_slope(b, [cap, ring, mark])
        out += [cap, ring, mark]
        co = [v.co for v in cap.data.vertices]
        at = tuple((min(c[k] for c in co) + max(c[k] for c in co)) / 2 for k in range(3))
        controls[f"lamp_button_{i}"] = {"of": "desk", "parts": [cap], "at": at, "on": LIT}
    return out, controls


def pen(m, whole=True):
    """Light pen in its holder, its light pipe led away to the rear."""
    p, z = lay.PEN, lay.TABLE
    x, y0, y1 = p["x"], p["y"], p["y"] + p["d"]
    out = [slab("holder", x - 21, x + 21, y0 + 14, y1 - 14, z, z + 5, m["g2_case"], 1.2, 2)]
    for y in (y0 + 34, y1 - 40):  # two forks carry it
        fork = [
            (x - 13, z + 4),
            (x + 13, z + 4),
            (x + 13, z + 23),
            (x + 8, z + 25),
            (x + 5.5, z + 15.6),
            (x - 5.5, z + 15.6),
            (x - 8, z + 25),
            (x - 13, z + 23),
        ]
        out.append(geo.prism("fork", fork, "y", y, y + 9, m["g2_case"], 0.8, 1))
    c = z + 23.0
    f = y0 + 24  # rear end of the collar; the tip looks to the user
    out.append(turned("pen_tip", [(5.0, 0), (4.0, -12.0), (3.4, -12.6)], m["g2_tip"], x, c, 20))
    geo.move(out[-1], (0, f - 10, 0))
    collar = [(6.9, 0), (6.9, -3.2), (6.2, -3.7), (6.2, -5.0), (6.9, -5.5), (6.9, -8.0), (6.0, -9.0), (5.2, -10.2)]
    out.append(turned("pen_collar", collar, m["p7_black"], x, c, 20))
    geo.move(out[-1], (0, f, 0))
    out.append(turned("pen", [(5.8, 0), (7.4, -1.2), (7.4, -116.5), (7.0, -117)], m["g2_barrel"], x, c, 24))
    geo.move(out[-1], (0, y0 + 141, 0))
    # thumb slide of the shutter: a ribbed button in a slot along the top
    s0, s1 = f + 22, f + 46
    out.append(slab("pen_slot", x - 2.4, x + 2.4, s0, s1, c + 6.6, c + 7.5, m["p7_black"], 0.3, 1))
    out.append(slab("pen_slide", x - 3.2, x + 3.2, s0 + 4, s0 + 15, c + 6.8, c + 8.9, m["p7_chrome"], 0.4, 1))
    for k in range(5):
        q = s0 + 5.2 + 2.1 * k
        out.append(slab("pen_rib", x - 3.0, x + 3.0, q, q + 1.0, c + 8.8, c + 9.7, m["p7_chrome"]))
    out.append(stick("pen_neck", (x, y0 + 140, c), (x, y1 - 2, c), 5.4, 3.6, m["p7_black"], 14))
    t = z + 3.8
    way = [
        (x, y1 - 8, c),
        (x + 2, y1 + 16, c - 3),
        (x + 9, y1 + 44, t + 3),
        (x + 12, y1 + 82, t),
        CORNER,
    ]
    if whole:  # up in front of the right edge of the tube plate, over it and into the oval hole
        hx, hz = lay.BROW["hole"][:2]
        way += [on_face(227, -170, 9), on_face(229, -60, 5), on_face(228, 80, 5), on_face(222, 190, 8)]
        way += [(206, -46, hz + 2), (hx + 3, -24, hz + 4), (hx, 8, hz)]
    out.append(geo.tube("lead", way, 3.3, m["g2_lead"], 8, 6))
    return out


def leads(m):
    """From the keyboard and the button box, under the tube plate into the bay."""
    z = lay.TABLE + 3.2
    k, b = lay.KEYS, lay.BOX
    out = []
    y = k["y"] + k["d"]
    out.append(
        geo.tube(
            "lead",
            [
                (96, y - 3, z + 12),
                (97, y + 12, z + 7),
                (100, y + 34, z),
                (108, y + 100, z),
                (104, lay.MID - 60, z),
                (104, lay.MID + 20, z),
            ],
            2.9,
            m["g2_lead"],
            8,
            6,
        )
    )
    y = b["y"] + b["d"]
    out.append(
        geo.tube(
            "lead",
            [
                (-60, y - 3, z + 12),
                (-60, y + 10, z + 7),
                (-58, y + 30, z),
                (-50, lay.MID - 40, z),
                (-50, lay.MID + 20, z),
            ],
            2.9,
            m["g2_lead"],
            8,
            6,
        )
    )
    return out
