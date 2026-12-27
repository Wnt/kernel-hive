"""How the exhibit comes apart. One cabinet opens, the control unit: both panes lift out, three cards are drawn, one of them turns to show its
two sides, the sheets under the desk fold down and the rear doors open on the wiring. The other three stay closed, and so do all desks: no picture
shows what is under a desk panel. The outside is that of the closed model, from the same functions. Sources: besm6.sources.md, "Inside"."""

import math

import commodore as cbm
import geo
import openable as op
import pipeline as pl
from machines import bbc_slim as slim
from machines import besm6_cabinet as cabinet
from machines import besm6_desk as desk
from machines import besm6_inside_layout as inn
from machines import besm6_layout as lay
from machines import besm6_tez as tez
from machines import besm6_wiring as wiring
from machines import place
from machines.besm6_mesh import Sheet

STEPS = (
    "Lift out the front pane",
    "Lift out the rear pane",
    "Draw out three cards",
    "Bring one card forward",
    "Turn the card round",
    "Fold down the sheets under the desk",
    "Open the rear doors",
)
UU = inn.UNIT
OPEN = lay.OPEN
CUT = 10  # the left pane ends this much lower behind the upper track, so that it can be lifted over the lower one
LEAN = 15  # degrees; the panes end up leaning on the front edge of the desk board
NAMES = ("BRUS, buffer registers", "UU, control unit", "AU, arithmetic unit", "UVU, control of the external units")
IDS = ("brus", "uu", "au", "uvu")
DESKS = {
    "brus": "The desk has two blocks of keys in seven rows.",
    "au": "The desk shows the state of the drums and tapes.",
    "uvu": "The desk has a voltmeter, a thermometer and a loudspeaker.",
}


def window_open(m, arts):
    """The window of the closed model without its dark wall behind the open places, and without the cards that are drawn out."""
    flat, i = arts["flat"], UU
    s, c = Sheet(flat), Sheet(flat)
    y, b = lay.STRIP_Y, OPEN + 14
    half = lay.SLOTS * lay.PITCH / 2
    z0, z1 = lay.SILL_TOP - 14, lay.H - lay.TOP + 12
    back = lay.CARD_BACK + 6

    def flat_quad(x0, x1, za, zb, yy, paint):
        s.quad([(x0, yy, za), (x1, yy, za), (x1, yy, zb), (x0, yy, zb)], paint)

    edge = z0
    for r in (3, 2, 1, 0):  # dark wall, with openings where a place is open
        za, zb = lay.CARD_FOOT[r] - 6, lay.CARD_FOOT[r] + lay.CARD_H + 6
        flat_quad(-b, b, edge, za, back, "bm_void")
        x = -b
        for p, q in inn.gaps(r):
            flat_quad(x, inn.place_x(p) - 7.5, za, zb, back, "bm_void")
            x = inn.place_x(q) + 7.5
        flat_quad(x, b, za, zb, back, "bm_void")
        edge = zb
    flat_quad(-b, b, edge, z1, back, "bm_void")
    for k in (-1, 1):
        for ya, yb, col in ((41, y + 4, "bm_pale"), (y + 4, back, "bm_void")):
            q = [(k * b, ya, z0), (k * b, yb, z0), (k * b, yb, z1), (k * b, ya, z1)]
            s.quad(q if k < 0 else q[::-1], col)
        x0, x1 = sorted((k * half, k * b))
        flat_quad(x0, x1, z0, z1, y + 3, "bm_void")
    s.quad([(-b, 41, z0), (b, 41, z0), (b, back, z0), (-b, back, z0)], "bm_void")
    s.quad([(-b, back, z1), (b, back, z1), (b, 41, z1), (-b, 41, z1)], "bm_void")
    for n, (za, zb) in enumerate(lay.STRIPS):
        top = z1 if n == 0 else zb + 2
        low = za - 2
        flat_quad(-b, b, low, top, y, "bm_pale")
        flat_quad(-half, half, za, zb, y - 0.6, arts["strips"][i][n])
        s.quad([(-b, back, low), (b, back, low), (b, y, low), (-b, y, low)], "bm_card")
        s.quad([(-b, y, top), (b, y, top), (b, back, top), (-b, back, top)], "bm_card")
    for ya in (17, 31):
        for za, zb in ((lay.SILL_TOP, lay.SILL_TOP + 7), (lay.H - lay.TOP - 16, lay.H - lay.TOP)):
            flat_quad(-OPEN, OPEN, za, zb, ya, "bm_seam" if ya > 20 else "bm_pale")
    pics = {k: list(v) for k, v in arts["cards"].items()}
    away = {(q[0], q[1]) for q in inn.PULLED.values()}
    for r, foot in enumerate(lay.CARD_FOOT):
        for j, kind in enumerate(lay.runs(lay.CARDS[i][r])):
            if kind == "." or (r, j) in away:
                continue
            pic = pics[kind][(j * 7 + r * 5 + i * 11 + (j * j) % 13) % len(pics[kind])]
            x0 = -half + j * lay.PITCH + 1
            x1, za, zb, f, g = x0 + lay.CARD_W, foot, foot + lay.CARD_H, lay.CARD_Y, lay.CARD_BACK
            c.quad([(x0, f, za), (x1, f, za), (x1, f, zb), (x0, f, zb)], pic)
            c.quad([(x0, g, za), (x0, f, za), (x0, f, zb), (x0, g, zb)], "bm_card")
            c.quad([(x1, f, za), (x1, g, za), (x1, g, zb), (x1, f, zb)], "bm_card")
    d = Sheet(flat)
    axis = ((1, 0, 0), (0, 0, 1), (0, -1, 0))
    for k in range(12):
        d.dome((-561 + 102 * k, 0, 935), axis, ((5.8, 0), (4.4, 2.4), (2.2, 3.4), (0, 3.6)), "bm_dull", 10)
    for z in (1766, 1404, 1043):
        for k in (-1, 1):
            d.dome((k * 612, 0, z), axis, ((4.2, 0.2), (0, 0.2)), "bm_void")
    return [s.object("window", m["print"]), d.object("dots", m["print"])], [c.object("ends", m["print"])]


def open_kit(a, arts, m, at, turned):
    flat = arts["flat"]
    mat = pl.material("bm_inside", "#ffffff", 0.6, tex=f"{a}/besm6_inside.png")
    caps, marks = desk.caps(m, arts), desk.decals(m, arts)
    P, parts, glass = op.Part, [], []

    def paint(obs):
        cbm.swatch(obs, flat, m["print"])
        return obs

    for i, (x, y, turn) in enumerate(lay.PLACES):

        def put(obs, x=x, y=y, turn=turn):
            return place(obs, (x, y, 0), turn)

        tops = [*desk.shell(m, i), *desk.board(m, i, arts["wood"], flat), *desk.handles(m, i)]
        small = [caps[i], desk.screws(m, i, flat), *(o for d, o in marks if d == i)]
        if i == 1:
            small.append(desk.control_knobs(m, flat))
        if i == 3:
            tops += desk.meters(m, flat)
        shell = cabinet.frame(m) + cabinet.roof(m, flat) + cabinet.sides(m)
        n = IDS[i]
        if i != UU:
            inside, ends = cabinet.window(m, arts, i)
            shell += cabinet.backing(m) + inside + tops + cabinet.fronts(m) + [o for d in cabinet.doors(m) for o in d]
            parts.append(
                P(
                    f"cabinet_{n}",
                    f"Cabinet {NAMES[i]}",
                    paint(put(shell)),
                    ao=(1024, 1024),
                    note="Built like the control unit; it stays closed here.",
                )
            )
            parts.append(
                P(
                    f"cards_{n}",
                    f"Cards and keys of {n.upper()}",
                    paint(put(ends + small)),
                    parent=f"cabinet_{n}",
                    note=f"The ends of the cards carry lamps and test sockets. {DESKS[n]}",
                )
            )
            glass += put(cabinet.panes(m["clear"]))
            continue
        inside, ends = window_open(m, arts)
        left, right = cabinet.panes(m["clear"])
        for v in left.data.vertices:
            if v.co.z > 1000:
                v.co.z -= CUT
        across, up = turned(UU, (1, 0, 0)), (0, 0, 1)

        def lift(step, x, before, y, top):
            """Out of its tracks: up over the lower track if it is the inner pane, lower edge outwards, away, and down to
            lean on the desk board, the second pane on the first:
            the boards of the neighbours leave 800 mm between them."""
            tall = top - lay.SILL_TOP - 1
            c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
            foot = -668 - before - 765 * s / c  # the lower edge on the floor, so that the pane touches the board at 765
            end = (foot + tall * s - y, 2 + tall * c - top)
            rise = CUT - 1.5 if y > 20 else 0
            pin = at(UU, (0, y, top))
            sink = -24 if y > 20 else 0
            out = -790
            return [
                op.move(step, (0, 0, rise), (0, 0.1)), op.hinge(step, pin, across, -3, (0.1, 0.2)), op.move(step, (0, 0, sink - rise), (0.2, 0.3)),
                op.move(step, turned(UU, (x, out, 0)), (0.3, 0.6)), op.hinge(step, pin, across, 3 - LEAN, (0.6, 0.9)),
                op.move(step, (0, 0, end[1] - sink), (0.55, 0.9)), op.move(step, turned(UU, (0, end[0] - out, 0)), (0.9, 1)),
            ]  # fmt: skip

        def card(name, put=put):
            r, j, kind, _ = inn.PULLED[name]
            return put(
                [tez.card(name, arts, mat, kind, name == "shown", (inn.place_x(j), lay.CARD_Y, lay.CARD_FOOT[r]))]
            )

        def drawn(name, span):
            return op.move(3, turned(UU, (0, -inn.PULLED[name][3], 0)), span)

        r, j, _, far = inn.PULLED["shown"]
        mid = at(UU, (inn.place_x(j), lay.CARD_Y + inn.DEEP / 2, lay.CARD_FOOT[r]))
        show = [
            drawn("shown", (0, 0.8)), op.move(4, turned(UU, (0, -260, 0)), (0, 0.5)), op.move(4, turned(UU, (-150, 0, 0)), (0.3, 1)), op.move(4, (0, 0, -170), (0.3, 1)),
            op.hinge(4, mid, up, -90, (0.45, 1)), op.hinge(5, mid, up, 180),
        ]  # fmt: skip
        parts += [
            P("cabinet_uu", "Cabinet UU, control unit", paint(put(shell + inside)), ao=(1024, 1024), mates=("desk_uu",), note="It directs the work of the other units. It is the one that opens here."),
            P("cards_uu", "Cards in their places", paint(put(ends)), parent="cabinet_uu", note="Four rows of 75 places. The names of the units stand on the strips above them."),
            P("desk_uu", "Desk of the control unit", paint(put(tops)), parent="cabinet_uu", ao=(1024, 1024), mates=("cabinet_uu",), note="No picture shows what is under the panel, so it stays closed."),
            P("keys_uu", "Keys and lettering", paint(put(small)), parent="desk_uu", note="98 keys on the desk of the control unit."),
            P("pane_front", "Front pane", put([right]), lift(1, -205, 0, 14, lay.H - lay.TOP - 1), note="Two panes slide in tracks and overlap in the middle. How they come out is an estimate."),
            P("pane_rear", "Rear pane", put([left]), lift(2, 165, 6, 24, lay.H - lay.TOP - 1 - CUT), note="It slides in the track behind the front pane."),
            P("sockets", "Sockets behind the cards", put([wiring.front_side(arts, mat)]), parent="cabinet_uu", note="Two steel pins guide each card. Bare wires join the same contact of all sockets; the rest is wired by hand."),
            P("wiring", "Wiring side", put([wiring.rear_side(arts, mat)]), parent="cabinet_uu", note="Seen in photos only from the front through an empty rack; the view from the rear is an estimate."),
            P("card_shown", "Card marked \u0423", card("shown"), show, note="Four equal circuits one above the other: transistors in round cans, small transformers, resistors and diodes. The lamps and test sockets are on its end."),
            P("card_two", "Card marked \u0423\u0420", card("two"), [drawn("two", (0.15, 0.9))], note="Brown strips hold the transistors by their tops."),
            P("card_three", "Second card marked \u0423\u0420", card("three"), [drawn("three", (0.3, 1))], note="The same kind as the other card marked УР."),
        ]  # fmt: skip
        for s, q, low, door in zip((-1, 1), ("left", "right"), cabinet.fronts(m), cabinet.doors(m), strict=True):
            if s > 0:  # dark laps behind the gaps; the sheet and the door that carry them open last
                low = geo.join([low, geo.box("lap", (44, 2, 524), (0, 11.8, lay.LOW + 4), m["bm_void"], 0)], "low")
                door = [
                    *door,
                    geo.box(
                        "lap", (44, 2, lay.H - lay.TOP - lay.LOW - 8), (0, lay.D - 11.8, lay.LOW + 4), m["bm_void"], 0
                    ),
                ]
            foot = at(UU, (0, 9, lay.LOW + 2))
            span = (0, 0.75) if s < 0 else (0.12, 0.87)
            parts.append(P(f"sheet_{q}", f"Sheet under the desk, {q}", paint(put([low])), [
                op.hinge(6, foot, across, 90, span), op.move(6, turned(UU, (0, -34, 0)), (0.3, 0.87)), op.move(6, (0, 0, 2.5 - lay.LOW), (0.87, 1)),
            ], ao=(256, 256), note="How the sheet is held is an estimate."))  # fmt: skip
            pin = at(UU, (s * 582, lay.D - 6, 950))
            parts.append(P(f"door_{q}", f"Rear door, {q}", paint(put(door)), [op.hinge(7, pin, up, s * -100, (0, 0.9) if s < 0 else (0.1, 1))],
                           ao=(256, 512), note="No picture shows the rear of a cabinet: an estimate."))  # fmt: skip
    parts.append(
        P(
            "glass",
            "Glass of the closed cabinets",
            glass,
            note="Panes in front of the cards of the other three cabinets.",
        )
    )
    part = {p.id: p for p in parts}
    for p in parts:
        if p.id != "card_three":
            slim.trim(p, 128)
    (r, j, _, _), (q, i, _, _) = inn.PULLED["two"], inn.PULLED["three"]
    by = (inn.place_x(i) - inn.place_x(j), 0, lay.CARD_FOOT[q] - lay.CARD_FOOT[r])
    slim.twin(part["card_three"], part["card_two"], turned(UU, by))
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["body", "room", "cards", "desk", "small", "words"],
        "at": (0, 0, 0),
    }
