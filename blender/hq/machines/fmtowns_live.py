"""What lights and opens on the FM TOWNS Model 2F: the CD door on its spring, the dust flaps of the two diskette drives, the flap
of a PAD & MOUSE socket, the lid over the memory card slot, and the lamps. docs/lab/HQ-LIVE-PARTS.md; the tower's own frame
(fmtowns_tower.py); sources and estimates: fmtowns.sources.md, "Lamps and parts that open". Names fill_... are left out of the open version.
"""

import math

import geo
import ports
from commodore_live import named

from machines import fmtowns_tower as tw

GREEN, RED = "#7dff3c", "#ff3b20"
HINGE = (1.5, 76.4)  # y, z of the CD door's hinge
FLAP = (3.0, 18.7)  # y, z of a dust flap's upper rear edge, in the drive's own frame
SLOT = (4.6, 96.8, 11.6, 18.9)  # opening behind it
PAD = (5.0, 20.2)  # y, z of the upper rear edge of the socket's flap
LID = (-41.6, 286.0, 36.8, 106.0)  # middle and size of the card lid


# --- lamps -------------------------------------------------------------------


def band(pts, w):
    """Outline of a line of width `w` along `pts`."""
    a, b = [], []
    for i, (x, z) in enumerate(pts):
        (x0, z0), (x1, z1) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        q = math.hypot(x1 - x0, z1 - z0)
        n = ((z0 - z1) / q * w / 2, (x1 - x0) / q * w / 2)
        a.append((x + n[0], z + n[1]))
        b.append((x - n[0], z - n[1]))
    return a + b[::-1]


def cd_window(m):
    """The word CD in its frame: faint lines in the sheet until they light up."""
    x, z = -45.4, 61.4
    y0, y1 = 0.0, 0.3
    frame = [(-8.6, -2.6), (-8.6, 2.7), (8.6, 2.7), (8.6, -2.6), (8.0, -2.6), (8.0, 2.1), (-8.0, 2.1), (-8.0, -2.6)]
    foot = [(-8.6, -2.6), (8.6, -2.6), (8.6, -3.2), (-8.6, -3.2)]
    arc = lambda a, b, n: [(math.cos(math.radians(a + (b - a) * i / n)), math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]  # noqa: E731
    c = [(-2.1 + 1.6 * p, 1.35 * q - 0.5) for p, q in arc(45, 315, 9)]
    d = [(0.7, 0.85), (0.7, -1.85), *((2.0 + 1.3 * p, 1.35 * q - 0.5) for p, q in arc(-90, 90, 6)), (0.95, 0.85)]
    return [geo.prism("cdlamp", ports.at(q, x, z), "y", y0, y1, m["cdoff"]) for q in (frame, foot, band(c, 0.5), band(d, 0.5))]


def level(m):
    """Ten bars of the sound level, MIN to MAX."""
    return [geo.box(f"level{i}", (6.35, 0.6, 2.4), (-15.1 + 6.6 * i, 1.6, 60.4), m["levoff"], 0) for i in range(10)]


# --- CD door ------------------------------------------------------------------


def door_inside(m):
    """Inner side of the door: a smoked moulding with a rim, the clamp that holds the disc and the toothed arm of its brake."""
    k = m["smoked"]
    lp = lambda g, y: geo.xz(tw.door_outline(g), y)  # noqa: E731
    rim = geo.loft("doorrim", [lp(1.4, 2.8), lp(1.4, 13.0), lp(3.0, 13.0), lp(3.0, 2.8)], k, False, False)
    ring = lambda q, y: geo.xz(tw.circle(q, 32), y)  # noqa: E731
    clamp = geo.loft("clamp", [ring(tw.HUB, 0.6), ring(tw.HUB, 10.6), ring(tw.HUB - 0.5, 11.0), ring(14, 11.0), ring(13.4, 5.0)], m["dark"], False, True)
    chuck = geo.loft("chuck", [geo.xz(ports.circle(r, 12, tw.CDX, tw.CDZ), y) for r, y in ((6.5, 5.0), (6.0, 7.4), (3.0, 7.8))], m["gsteel"], False, True)
    out = [rim, clamp, chuck]
    for a in (35, 145, 215, 325):  # ledges for the edge of the disc
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(geo.box("discledge", (7, 9.2, 2.2), (tw.CDX + 57 * c, 7.4, tw.CDZ + 57 * s * 0.98 - 1.1), k, 0))
    hy, hz = HINGE
    teeth = [(21.8 if i % 4 < 2 else 20.2, -4 + 2.0 * i) for i in range(24)]
    arm = [(hy + r * math.cos(math.radians(a)), hz + r * math.sin(math.radians(a))) for r, a in [*teeth, (15.0, 42), (15.0, 8), (4.0, 20), (3.0, -4)]]
    out.append(geo.prism("brake", arm, "x", -62.4, -60.2, m["dark"]))
    return out


def dark_back(door, mat):
    """The painted moulding is bare and smoked on its inner side."""
    door.data.materials.append(mat)
    for p in door.data.polygons:
        if p.normal.y > 0.9:
            p.material_index = len(door.data.materials) - 1


def spring(m):
    """The spring that throws the door open, beside its hinge."""
    st = [(2.6 if i % 2 else 2.0, 50.0 + 0.9 * i) for i in range(10)]
    return geo.loft("spring", [geo.yz(ports.circle(r, 8, 19.0, 80.0), x) for r, x in st], m["gsteel"])


# --- diskette drives ------------------------------------------------------------


def drive_slot(m, bezel, n):
    """Opening, sprung flap and what one sees behind it; `n` is the number of the drive."""
    x0, x1, z0, z1 = SLOT
    geo.cut(bezel, [geo.box("t", (x1 - x0, 14, z1 - z0), ((x0 + x1) / 2, 7, z0), None, 0)], m["black"])
    ring = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    y, z = FLAP
    p = [geo.box(f"dflap{n}", (91.4, 1.2, z - 12.3), ((x0 + x1) / 2, y - 0.6, 12.3), m["drive"], 0.25, 1)]
    p.append(geo.loft("fill_dwell", [geo.xz(ring, q) for q in (8.9, 37.0)], m["black"], False, True))
    p += [geo.box("fill_dmech", (5, 24, 1.4), (x, 24.8, 11.9), m["gsteel"], 0) for x in (8, 93.4)]  # rails, head and its spring plate
    p.append(geo.box("fill_dmech", (74, 13, 0.8), (50.7, 30, 17.4), m["zinc"], 0))
    p.append(geo.box("fill_dmech", (9, 9, 2.0), (50.7, 32, 15.2), m["dark"], 0))
    p.append(geo.box("fill_dmech", (3, 16, 3.0), (80, 28, 14.4), m["gsteel"], 0))
    p.append(geo.box("fill_drive", (101.6, 112, 24.4), (50.8, 93.4, 0.5), m["void"], 0))
    return p


# --- socket flap and card lid -------------------------------------------------------


def pad_well(m, x, z):
    """Behind the left PAD & MOUSE flap: a nine-way connector with pins at the end of a dark shaft."""
    lp = lambda y: geo.xz(geo.rrect(23.6, 10.2, 0.6, 2, x, z), y)  # noqa: E731
    out = [geo.loft("well", [lp(8.9), lp(27.0)], m["black"], False, True)]
    out += ports.dsub(m, {}, 9, x, z, 20.0, male=True, posts=False, size=(17.0, 8.4, 25))
    for i, o in enumerate(out):
        o.name = f"fill_pad{i}"
    return out


def card_well(m, ob):
    """Opening for the memory card in the top cover, and the lid over it."""
    x, y, w, d = LID
    h = tw.H
    geo.cut(ob, [geo.prism("t", geo.rrect(w + 0.6, d + 0.6, 4.3, 4, x, y), "z", h - 8, h + 5, None)], m["groove"])
    lp = lambda a, b, r, z: geo.xy(geo.rrect(a, b, r, 4, x, y), z)  # noqa: E731
    out = [geo.prism("cardlid", geo.rrect(w, d, 4, 4, x, y), "z", h - 1.6, h, m["body"])]
    out.append(geo.loft("fill_card", [lp(w + 0.7, d + 0.7, 4.3, h - 1.8), lp(w + 0.7, d + 0.7, 4.3, h - 10), lp(20, 94, 1, h - 10), lp(12, 88, 1, h - 14)], m["smooth"], False, False))
    out.append(geo.loft("fill_card", [lp(12, 88, 1, h - 14), lp(12, 88, 1, h - 30)], m["black"], False, True))
    out.append(geo.box("fill_card", (1.0, 87, 7), (x + 5.4, y, h - 22), m["gsteel"], 0))
    out.append(geo.box("fill_card", (6.0, 62, 6), (x - 0.6, y + 8, h - 26), m["dark"], 0.4, 1))
    out.append(geo.box("fill_card", (2.6, 57, 0.4), (x - 0.6, y + 8, h - 20.2), m["void"], 0))
    out.append(geo.box("fill_card", (7.0, 14, 9), (x - 0.6, y - 35, h - 26), m["dark"], 0.4, 1))
    return out


# --- what the hall reads ---------------------------------------------------------------


def middle(parts):
    co = [v.co for o in parts for v in o.data.vertices]
    return tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))


def controls(tower, monitor, at):
    """`tower` and `monitor` are the placed parts; `at` is where the tower stands."""
    body = [o for parts in tower.values() for o in parts]
    here = lambda y, z, x=0.0: (at[0] + x, at[1] + y, at[2] + z)  # noqa: E731

    def lamp(obs, name, on, of="system"):
        p = named(obs, name)
        return {"of": of, "parts": p, "at": middle(p), "on": on}

    def push(name, depth, label, **more):
        p = named(body, name)
        return {"of": "system", "parts": p, "at": middle(p), "press": (0, depth, 0), "name": label} | more

    def part(names, pivot, label, deg, time):
        return {"of": "system", "parts": named(body, *names), "at": pivot, "name": label, "open": {"axis": (1, 0, 0), "deg": deg, "time": time}}

    out = {
        "lamp_power": lamp(body, "lamp", GREEN),
        "lamp_cd": lamp(body, "cdlamp", GREEN),
        "lamp_fd0": lamp(body, "led0", RED),
        "lamp_fd1": lamp(body, "led1", RED),
        "lamp_monitor": lamp(monitor, "lamp", GREEN, "monitor"),
        "door_cd": part(DOOR, here(*HINGE, tw.CDX), "CD door", 62, 0.9),
        "button_cd": push("open", 1.4, "OPEN button of the CD door", works="door_cd"),
        "button_power": push("powerkey", 0.8, "Power button"),
        "flap_pad": part(("padflap",), here(*PAD, 13.2), "Flap of a PAD & MOUSE socket", 80, 0.2),
        "lid_card": part(("cardlid",), here(LID[1] - LID[3] / 2, tw.H, LID[0]), "Lid of the memory card slot", 100, 0.4),
    }
    out |= {f"lamp_level_{i}": lamp(body, f"level{i}", GREEN if i < 7 else RED) for i in range(10)}
    for i, z in enumerate(tw.DRIVES):
        out[f"flap_fd{i}"] = part((f"dflap{i}",), here(tw.DRIVE_Y + FLAP[0], z + FLAP[1], -2.0), f"Flap of diskette drive {i}", 80, 0.15)
        out[f"button_fd{i}"] = push(f"eject{i}", 2.0, f"Eject button of drive {i}")
    return out


DOOR = ("door", "hub", "lens", "d_towns0", "d_ring", "d_cd", "doorrim", "clamp", "chuck", "discledge", "brake")
