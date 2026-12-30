"""DEC LA36 DECwriter II, the hard-copy console that stood beside the DECSYSTEM-2020, PDP-11/70 and VAX-11/780.
World frame: floor z = 0 (not a desk top), middle of the machine x = 0, middle of the housing's depth y = 0, front -Y, millimetres.
Sizes, photos, estimates: sources.md. It has no screen.

How it comes apart (LA36 Maintenance Manual EK-LA36-MM-001, chapter 3 and Figure 3-1):
1. panel_sheet: tear the paper off above the tractors and take the printed end away, up and back.
2. panel_cover: lift the printer cover by its front edge; it turns 78 deg on two hinges at the rear.
   The clear window goes with it; tractors, shafts, ribbon reels, print head and the paper in the tractors stay.
The rear door (four screws at its foot, latches on top) and the housing are modelled shut."""

import geo
from commodore import swatch
from machines import paint, place
from machines.la36 import art as la36_art, case as la36_case, keys as la36_keys, mech as la36_mech

AT = (0, -la36_case.REAR / 2, 0)


def art(a):
    return la36_art.artwork(a)


def far_solids(m):
    c = m["cream"]
    b = la36_case.slab
    x0, x1, y0, y1 = la36_case.COL

    body = la36_case.body(n=6)
    body.data.materials.append(c)
    geo.bevel(body, 6.5, 1, 40)
    bay = [[geo.Vector((x, y, z)) for x, y, z in q] for q in (((-283, 169, 764.3), (283, 169, 764.3), (299, 4, 726), (-299, 4, 726)), ((-293, 181, 830), (293, 181, 830), (303, 0, 790), (-303, 0, 790)))]
    geo.cut(body, [geo.loft("s", bay, None)], c)
    out = [body, geo.loft("f", [geo.xy([(-x, a), (x, a), (x, e), (-x, e)], z) for x, a, e, z in ((330, 20, 584, 668), (344, 6, 602, 687))], c)]
    side = [(306, 779), (326, 851), (480, 851), (490, 779)]
    out += [geo.prism("f", side, "x", a, e, c) for a, e in ((-273, -230.5), (229, 272))]
    out.append(geo.prism("f", [(321, 779), (326, 834), (359, 834), (366, 779)], "x", -305.5, -272, c))
    px0, px1 = la36_mech.PAPER_X
    out.append(geo.prism("f", [(368, 779), (380, 847), (468, 847), (486, 779)], "x", -231, 229.5, c))
    back = [(331, 779), (331, 838), (343, 849.2), (479, 846), (490, 822), (508, 801), (535, 793), (606, 788), (621, 768), (629, 660), (637, 520)]
    front = [(262, 57), (318, 59), (338, 73), (346, 110), (347, 300), (344, 668)]
    under = [(y - 3, z) if y > 610 else (y, z - 3) if y > 340 else (y + 3, z) for y, z in back]
    behind = [(y, z - 1.5) if z < 70 else (y + 3, z) for y, z in front]
    for line, inner in ((back, under), (front, behind)):
        out.append(geo.prism("f", [*line, *reversed(inner)], "x", px0, px1, c))
    out.append(b("f", px0, px1, 199, 479, 0.4, 56, c))
    for x, s in ((la36_mech.PIN, -1), (la36_mech.PIN + 365.1, 1)):
        q = sorted((x - s * 14, x + s * 31))
        out.append(b("f", *q, 325, 352, 780, 848, c))
    out.append(geo.cylinder("f", 25.6, -342, -312, "x", c, la36_mech.SHAFT, 14))
    out.append(geo.cylinder("f", 6, -314, -300, "x", c, la36_mech.SHAFT, 6))
    for s in (-1, 1):
        a, e = sorted((s * x0, s * x1))
        out.append(b("f", a, e, y0, y1, 49, 668, c))
        out.append(b("f", a, e, 66, 588, 24, 49.6, c))
        for y in (92, 562):
            out.append(geo.loft("f", [geo.xy(geo.rrect(2 * r, 2 * r, r - 0.01, 1, (a + e) / 2, y), z) for r, z in ((18, 0), (18, 3.4), (7, 11.5), (5, 25))], c))
    out.append(b("f", -x0, x0, 364, 586, 311, 668, c))
    u, k = la36_keys.U, la36_art
    lay = la36_case.lay

    def rows(xa, xb, ra, rb, top):
        out.append(lay(geo.box("f", (xb - xa, (rb - ra) * u, top + 4), ((xa + xb) / 2, k.ROW1 - (ra + rb - 1) / 2 * u, -4), c, 0)))

    e = k.ESC_X - u / 2
    rows(e, e + 16 * u, 0, 2, 4.5)
    rows(e - 0.25 * u, e + 15.75 * u, 2, 4, 4.5)
    rows(e + 2.7 * u, e + 11.3 * u, 4, 5, 4.5)
    rows(k.PAD_X - 2 * u, k.PAD_X + 2 * u, 0, 4, 4.5)
    out.append(lay(geo.box("f", (4 * k.CTRL_P, 2 * u, 8.5), (k.CTRL_X + 1.5 * k.CTRL_P, 57.2, -4), c, 0)))
    return place(out, AT)


def build(a, arts):
    m = la36_case.materials(a)
    house, deck = la36_case.housing(m)
    lid = [*la36_case.cover(m, deck), *la36_case.window(m, arts)]
    mech = la36_mech
    low, high = mech.paper(m, arts)
    tractors = [*mech.tractor(m, arts, mech.PIN, -1), *mech.tractor(m, arts, mech.PIN + 365.1, 1)]
    machine = [house, *la36_keys.bezel(m, arts), *mech.mechanism(m), *tractors, *mech.knob(m), *la36_case.stand(m, arts), *la36_case.rear(m, arts), *low]
    keys = la36_keys.caps(m, arts)
    cables = mech.cords(m)
    for group in (machine, lid, high, keys, cables):
        place(group, AT)
        swatch(group, arts["plain"], m["plain"])
    pivot = (0, 505 + AT[1], 778)
    return {
        "groups": {"terminal": machine, "keyboard": keys, "cables": cables},
        "controls": la36_keys.controls(machine),
        "panels": {
            "panel_sheet": {"of": "terminal", "parts": high, "pivot": (0, 345 + AT[1], 849), "move": (0, 330, 160), "order": 1},
            "panel_cover": {"of": "terminal", "parts": lid, "pivot": pivot, "axis": (1, 0, 0), "deg": -78, "order": 2},
        },
        "ground": paint(m["cream"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
        "ao_size": {"terminal": (2048, 2048), "keyboard": (2048, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip


from machines.la36.open import open_art, open_kit  # noqa: E402, F401
