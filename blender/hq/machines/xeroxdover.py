"""Xerox Dover (1976), the laser printer that Xerox PARC built from the Xerox 7000 Reduction Duplicator; an Alto with Orbit cards drove it.

Origin on the floor under the middle of the footprint, front -Y, millimetres. 1651 long over receiving tray and paper feeder, body 1275, 44.8 in
high with the covers shut. Measures and what they rest on: xeroxdover_layout.py and xeroxdover.sources.md.

The paper for a live printout is the node `paper`: one US Letter sheet, 215.9 x 279.4 mm, blank, of its own material, uppermost in the receiving
tray at the LEFT end (-X). The paper goes in at the right end and comes out at the left (7000 manual, binder page 387), long edge first, and
the leading edge is the page's LEFT edge (Orbit guide, 3.1), face up: Spruce lists "first page at top of stack: no" for the Dover. So the top of
the page points to the rear and who stands in front reads it upright. u = 0 at the page's left (outer, lower) edge, u = 1 at its right; glTF
v = 0 at the top of the page (rear), v = 1 at its foot (front). xeroxdover.json gives the edge that left the machine last as `paper_out`.

Opening: `lid_left` and `lid_right` swing 65 degrees up on the hinge line at depth 800, height 1049; `door_left` and `door_right` on their outer edges.
"""

import math

import geo
import openable
import pipeline as pl
from machines import paint, xeroxdover_art
from machines import xeroxdover_case as case
from machines import xeroxdover_deck as deck
from machines import xeroxdover_engine as engine
from machines import xeroxdover_layout as lay
from machines import xeroxdover_open as opened


def art(a):
    return xeroxdover_art.artwork(a, lay)


def materials(a):
    inside = pl.material("inside", "#c9c9c9", 0.6, tex=f"{a}/xdv_sheet.png")
    inside["noao"] = True
    return {
        "inside": inside,
        "case": pl.material("case", "#cfcfc6", 0.5, grain=a, normal=0.3),
        "lid": pl.material("lid", "#a3a89e", 0.52, grain=a, normal=0.3),
        "blue": pl.material("blue", "#416abf", 0.42, grain=a, normal=0.16),
        "navy": pl.material("navy", "#1d232b", 0.5, grain=a, normal=0.3),
        "deck": pl.material("deck", "#25262a", 0.45, grain=a, normal=0.3),
        "sheet": pl.material("sheet", "#ffffff", 0.5, tex=f"{a}/xdv_sheet.png"),
        "paper": pl.material("paper", "#ffffff", 0.8, tex=f"{a}/xdv_paper.png"),
        "cord": pl.material("cord", "#1c1c1e", 0.6),
    }


def paper(m):
    """The printed sheet; Blender's v runs the other way from glTF's, so its v = 1 is the page's top."""
    (x0, z0), (x1, z1) = lay.sheet()
    h = lay.PAPER[1] / 2
    s, c = math.sin(math.radians(lay.SLOPE)), math.cos(math.radians(lay.SLOPE))

    def at(u, v):
        t = u + 0.5
        up = 1.6 * math.sin(math.pi * t)  # a sheet of paper lies with a slight bow
        return (x0 + (x1 - x0) * t - s * up, lay.SHEET_Y + 2 * h * v, z0 + (z1 - z0) * t + c * up)

    return geo.wrap_decal("paper", at, m["paper"], (0, 0, 1, 1), 8, 1)


ENGINE = (
    "base",
    "drum",
    "corotrons",
    "developer",
    "brush",
    "fuser",
    "drawer",
    "a_transport",
    "c_transport",
    "supplies",
)
DECK = (
    "psu",
    "shelf_left",
    "cage",
    "relay",
    "scanner_base",
    "laser",
    "optics",
    "drum_lid",
    "toner_lid",
    "pipes",
    "deck_floor",
)


def pieces(a, arts):
    """({part: objects}, {control: objects}, materials)."""
    m = materials(a)
    live = {}
    out = {
        "body": case.body(m, arts),
        "plinth": case.plinth(m, arts),
        "tray": case.tray(m, arts),
        "feeder": case.feeder(m, arts),
        "cables": case.cables(m),
    }
    for side, n in ((-1, "left"), (1, "right")):
        live[f"lid_{n}"] = case.lid(m, arts, side)
        live[f"door_{n}"] = case.door(m, arts, side)
    for n in ENGINE:
        out[n] = getattr(engine, n)(m, arts)
    for n in DECK:
        out[n] = getattr(deck, n)(m, arts)
    for i, n in enumerate(deck.CARDS):
        out["card_" + n] = deck.module(m, arts, i)
    out["shelf"], more = deck.shelf(m, arts)
    live |= more
    out["console"], more = deck.console(m, arts)
    live |= more
    return out, live, m


GREEN, RED, AMBER = "#58e07a", "#ff4a30", "#ffb02e"


def controls(live):
    """What works on it: docs/lab/HQ-LIVE-PARTS.md."""
    out = {}
    hinge = (lay.Y(lay.HINGE[0]), lay.HINGE[1])
    for n, x, s in (("left", (lay.BX[0] + lay.SPLIT) / 2, "Left"), ("right", (lay.SPLIT + lay.BX[1]) / 2, "Right")):
        out[f"lid_{n}"] = {
            "of": "printer",
            "parts": live[f"lid_{n}"],
            "at": (x, *hinge),
            "name": f"{s} top cover",
            "open": {"axis": (-1, 0, 0), "deg": lay.LID_DEG, "time": 1.4},
        }
    for n, x, d in (("left", lay.DOOR[0], -110), ("right", lay.DOOR[1], 110)):
        out[f"door_{n}"] = {
            "of": "printer",
            "parts": live[f"door_{n}"],
            "at": (x, lay.Y(lay.DOOR_D) - 2, 716),
            "name": f"{n.capitalize()} front door",
            "open": {"axis": (0, 0, 1), "deg": d, "time": 1.1},
        }
    for n, (u, v, _, col) in lay.LAMPS.items():
        out[n] = {"of": "printer", "parts": live[n], "at": lay.console(u, v, 3), "on": GREEN if col == "green" else RED}
    for n, (u, v, col) in lay.LEDS.items():
        out[n] = {"of": "printer", "parts": live[n], "at": lay.console(u, v, 3), "on": AMBER if col == "amber" else RED}
    s, c = math.sin(math.radians(lay.CONSOLE[4])), math.cos(math.radians(lay.CONSOLE[4]))
    for n in lay.KEYS:
        u, v, *_ = lay.KEYS[n]
        out[n] = {
            "press": (0, 2.6 * s, -2.6 * c),
            "of": "printer",
            "parts": live[n],
            "at": lay.console(u, v, 8),
            "behind": "lid_right",
        }
    out["button_local"] = {
        "press": (1.4, 0, 0),
        "of": "printer",
        "parts": live["button_local"],
        "at": lay.console(*lay.TOGGLE, 10),
        "behind": "lid_right",
    }
    for n in ("button_logic", "button_laser"):
        co = [v.co for o in live[n] for v in o.data.vertices]
        at = tuple((min(q[i] for q in co) + max(q[i] for q in co)) / 2 for i in range(3))
        out[n] = {
            "press": (0, 1.2, 0) if n == "button_logic" else (0, 0, -1.0),
            "of": "printer",
            "parts": live[n],
            "at": at,
            "behind": "lid_left",
        }
    return out


def build(a, arts):
    parts, live, m = pieces(a, arts)
    sheet = paper(m)
    for part, obs in (parts | live).items():
        for o in obs:
            o["part"] = part  # xeroxdover_open.py sorts by it
    body = [o for v in (parts | live).values() for o in v]
    return {
        "groups": {"printer": body}, "glass": sheet, "ground": paint(m["navy"]), "far": lambda: case.far(m, arts), "controls": controls(live),
        "ao_size": {"printer": (4096, 4096)}, "under": 126, "far_size": 2048,
    }  # fmt: skip


def open_art(a):
    return {}


def open_kit(a, arts):
    kit = build(a, arts)
    kit["groups"]["paper"] = [kit.pop("glass")]
    return opened.kit(a, arts, openable.closed(kit, "printer", "paper"))
