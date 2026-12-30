"""LA36 key panel: bezel with the stepped well, LK03 keys, pad of eight control keys, numeric pad, power rocker, lamps, badge.
Built flat (x, up the slope, height over the bay's floor), then laid on the slope by `la36_case.lay`."""

import geo
import keyboard as kb

from commodore_live import named
from machines.la36 import art as la
from machines.shared.apple_live import lamp
from machines.la36.case import lay, PANEL
from machines.vt100.case import inset
from parts import mark

U = kb.U
TOP = -1.0  # face of the bezel
CAPH = 9.5  # tops 4.5 mm over the bay's floor and level with the room, as solved from two photos


LAMPS = ("std", "alt", "paper", "select", "avail")  # from the left, as the words under them


def controls(placed):
    return {"lamp_" + n: lamp("terminal", named(placed, "lens_" + n), "#ff2414") for n in LAMPS}


def well():
    """Outline of the main opening: steps with the rows."""
    x = la.ESC_X
    v = la.ROW1

    def q(u, r):
        return (x + (u - 0.5) * U, v - (r - 0.5) * U)

    pts = [q(0, 0), q(0, 2), q(-0.25, 2), q(-0.25, 3), q(0.75, 3), q(0.75, 4), q(2.7, 4), q(2.7, 5), q(11.3, 5), q(11.3, 4), q(14.75, 4), q(14.75, 3), q(15.75, 3), q(15.75, 2),
           q(15.5, 2), q(15.5, 1), q(16, 1), q(16, 0)]  # fmt: skip
    return inset(pts, -1.1)


def bezel(m, arts):
    w, h = PANEL
    out = geo.rrect(2 * w - 1.2, h - 1.2, 4.6, 4, 0, h / 2)
    ob = geo.loft("bezel", [geo.xy(out, TOP - 2), geo.xy(out, TOP - 0.4), geo.xy(inset(out, 0.4), TOP)], m["bezel"])
    geo.cut(ob, [geo.prism("s", well(), "z", -20, 20, None)], m["dark"])
    x, p = la.CTRL_X, la.CTRL_P
    v0, v1 = la.CTRL_V[1] - U / 2 - 0.9, la.CTRL_V[0] + U / 2 + 0.9
    pad = 2 * U + 0.9
    holes = [geo.box("s", (4 * p + 1.4, v1 - v0, 40), (x + 1.5 * p, (v0 + v1) / 2, -20), None, 0),
             geo.box("s", (2 * pad, 2 * pad, 40), (la.PAD_X, la.ROW1 - 1.5 * U, -20), None, 0),
             geo.box("s", (31, 11, 40), (-208.4, 95.6, -20), None, 0)]  # fmt: skip
    geo.cut(ob, holes, m["dark"])
    parts = [ob]
    # power rocker, pressed to ON (its right end down)
    parts.append(geo.prism("rocker", [(-222.8, -6), (-222.8, 0.6), (-214, 4.4), (-194, -0.4), (-194, -6)], "y", -(la.ROW1 + 11), -(la.ROW1 + 1.4), m["ink"], 0.6, 1))
    geo.move(parts[-1], (0, 2 * la.ROW1 + 12.4, 0))
    for x, name in zip(la.LAMPS, LAMPS, strict=True):
        parts.append(geo.loft("lens_" + name, [geo.xy(geo.rrect(2 * r, 2 * r, r - 0.01, 3, x, 22), z) for r, z in ((2.3, TOP - 0.5), (2.3, TOP + 0.3), (1.6, TOP + 1.0), (0.6, TOP + 1.2))], m["lampoff"]))
        parts.append(geo.loft("lampring", [geo.xy(geo.rrect(2 * r, 2 * r, r - 0.01, 3, x, 22), z) for r, z in ((2.8, TOP - 0.5), (2.8, TOP + 0.12), (2.3, TOP + 0.12))], m["dark"], False, False))
    x0, v0, w0, h0 = la.CONTROL
    parts.append(mark(m, arts, "control", h0, (x0 + w0 / 2, v0 + h0 / 2, TOP + 0.12), (1, 0, 0), (0, 1, 0)))
    parts.append(geo.box("switchplate", (2 * w - 4, h - 4, 1), (0, h / 2, -9), m["dark"], 0))
    bw, bh = la.BADGE
    parts.append(geo.box("badge", (bw, bh, 1.0), (197, 133.0, -0.1), m["zinc"], 0.3, 1))
    parts.append(mark(m, arts, "badge", bh - 0.5, (197, 133.0, 1.02), (1, 0, 0), (0, 1, 0)))
    return [lay(p) for p in parts]


def caps(m, arts):
    ks = la.keys()
    kb.assign(ks, arts["keys"])
    shape = {0: (0.0, -12), 1: (0.0, -12), 2: (0.0, -12), 3: (0.0, -12), 4: (0.0, -11), 5: (0.0, -7)}
    ob = kb.caps("caps", ks, {"a": m["key"]}, arts["keys"]["white"], la.TOPCUT, CAPH, 0.5, shape, 1.7, True, 2, False)
    geo.move(ob, (0, la.ROW1, -5))
    return [lay(ob)]
