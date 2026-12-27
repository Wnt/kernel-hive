"""What works on the DECSYSTEM-2020: the four lamps of its switch panel, and the front door with a simple inside behind it
(docs/lab/HQ-LIVE-PARTS.md). Sources: ks10_racks.sources.md, "Lamps and parts that open".

The inside is only for near.glb: its object is named fill_, which the case and the opened cabinet leave out. It has the places
of ks10_racks_layout.py; the rows of boards are drawn, the frames and cables round them are shapes. The door takes all its
colours from the same sheet, so that it is one drawing."""

import math

import art
import geo
import inside_art as ia
import pipeline as pl
from commodore import swatch
from machines import ks10_racks_layout as lay
from machines.ks10_racks_inside_art import EXTRA

RED = "#ff2b23"
SIZE = (1536, 1536)
# the closed model's paints that the door carries, under their materials' names
DOOR = {"ks_door": (217, 218, 210), "ks_steel": (158, 161, 163), "ks_black": (16, 16, 18), "ks_char": (44, 44, 49), "ks_foam": (63, 58, 48), "ks_gold": (150, 136, 84)}  # fmt: skip
LAMPS = ("state", "fault", "power", "remote")  # from the left
CARDS = (*lay.CAGE, lay.CARD_Z[0] - 6, lay.CARD_Z[1] + 26)  # x and z of the drawing of the boards
OPTIONS = (lay.RX - 206, lay.RX + 184, *lay.WINDOW_Z)
BACK = 288.0  # the black behind begins here


def _picture(box, k, ground):
    x0, x1, z0, z1 = box
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((z1 - z0) * k)), ground)
    d = art.ImageDraw.Draw(im)

    def rect(a, b, c, e, ink):
        d.rectangle(((a - x0) * k, (z1 - e) * k, (b - x0) * k, (z1 - c) * k), fill=ink)

    return im, rect


def cards(k=2.2):
    """The card cage from the front: guides, the boards' metal edges with their number plates and levers, coloured capacitors
    on the memory boards, plastic handles on the small boards at the left."""
    im, rect = _picture(CARDS, k, (9, 9, 10))
    lo, hi = lay.CARD_Z
    metal, plate, lever = (142, 138, 122), (190, 184, 164), (182, 180, 172)
    for n in range(1, 30):
        x = lay.slot(n)
        rect(x - 4.4, x - 3, hi + 3, hi + 22, EXTRA["clip"])
        rect(x - 4, x + 4, lo - 5, lo - 1, (90, 92, 88))
        what = lay.BOARDS.get(n) or lay.REGULAR.get(n)
        if what:
            tint = {"chip": (34, 34, 36)}.get(what[2]) or EXTRA[what[2]]
            for i in range(26):
                rect(x + 1.4, x + 5.2, lo + 22 + 14 * i, lo + 30 + 14 * i, tint)
            rect(x - 1.8, x + 1.2, lo, hi, metal)
            for j, z in enumerate(lay.TABS):
                if what[1] >> j & 1:
                    rect(x - 2.4, x + 2.2, z - 6, z + 6, plate)
            for z in (lo, hi - 26):
                rect(x - 3, x + 3, z, z + 26, lever)
            continue
        small = [(r, q) for _, r, q in lay.SMALL.get(n, ())] + ([(lay.SINGLE[n][1], 1)] if n in lay.SINGLE else [])
        for row, rows in small:
            top = hi - row * lay.ROW
            for z in [top - lay.ROW * (i + 0.5) for i in range(rows)]:
                rect(x - 4.6, x + 4.6, z - 24, z + 24, EXTRA["magenta"])
                rect(x - 1.6, x + 1.6, z - 16, z + 16, (214, 170, 188))
    return im


def options(k=2.0):
    """The option drawer behind its windows: guides, magenta and white in turn, over the metal of the boards."""
    im, rect = _picture(OPTIONS, k, (14, 14, 15))
    z0, z1 = lay.WINDOW_Z
    for n in range(1, 25):
        x = lay.bay(n)
        rect(x - 1.8, x + 2.4, z0, z1, EXTRA["magenta"] if n % 2 == 0 else (150, 148, 142))
        rect(x + 3, x + 5.4, z0, z1, (74, 76, 74))
        for i in range(9):
            rect(x - 0.8, x + 1.2, z0 + 10 + 23 * i, z0 + 19 + 23 * i, (24, 20, 22))
    for z in (z0 + 34, z1 - 60):
        rect(OPTIONS[0], OPTIONS[1], z, z + 4, (110, 110, 106))
    return im


def flat(k=6):
    """Flat grey cable, 51 wide, across: forty wires, the first one red."""
    im = art.Image.new("RGB", (51 * k, 24), (148, 151, 156))
    d = art.ImageDraw.Draw(im)
    for i in range(40):
        x = (0.6 + 1.27 * i) * k
        d.rectangle((x, 0, x + 2, 24), fill=(104, 107, 112))
    d.rectangle((0, 0, 6, 24), fill=(150, 44, 44))
    return im


def artwork(a):
    from machines.ks10_racks_inside_art import fan_card

    pics = [("cards", cards()), ("options", options()), ("flat", flat()), ("torin", fan_card().convert("RGB"))]
    big = max(pics[3][1].size)
    if big > 480:
        pics[3] = ("torin", pics[3][1].resize([round(v * 480 / big) for v in pics[3][1].size], art.Image.LANCZOS))
    return ia.pack(pics, f"{a}/ks10_live.png", SIZE, EXTRA | DOOR)


# --- shapes ---------------------------------------------------------------------------------------------------------


def one_sheet(door, arts, a, y0):
    """The door's paints to the one sheet; `y0` is where the door's face stands on the floor."""
    mat = pl.material("ks_livedoor", "#ffffff", 0.5, tex=f"{a}/ks10_live.png", normal=0.6, grain=a)
    # the hats get no baked shade: shut, light creeps in over them in patches, which would show as stains
    bare = pl.material("ks_hat", "#%02x%02x%02x" % DOOR["ks_door"], 0.5)
    bare["noao"] = 1
    for ob in door:
        if ob.name.split(".")[0] == "hat":
            ob.data.materials[0] = bare
    swatch(door, {n: arts["live"][0][n] for n in DOOR}, mat)
    # black behind the slots, seen from outside only: from inside the open door one looks out through them
    shade = pl.material("ks_shade", "#030303", 1.0)
    shade.use_backface_culling = True
    door.append(
        geo.face(
            "fill_shade",
            [(x, y0 + 7.6, z) for x, z in ((-316, 604), (314, 604), (314, 782), (-316, 782))],
            (0, -1, 0),
            shade,
        )
    )


def _strips(k, pts, y, step=0.7):
    """Flat cable folded over from crease to crease, as flat pieces, each a little nearer than the one before."""
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(pts, pts[1:], strict=False)):
        n = math.hypot(x1 - x0, z1 - z0)
        dx, dz = (x1 - x0) / n, (z1 - z0) / n
        over = 22
        x0, z0, x1, z1 = x0 - dx * over, z0 - dz * over, x1 + dx * over, z1 + dz * over
        u, v, q = dz * 25.5, -dx * 25.5, y - step * i
        k.quad([(x0 - u, q, z0 - v), (x0 + u, q, z0 + v), (x1 + u, q, z1 + v), (x1 - u, q, z1 - v)], "flat")


def inside(arts, a):
    """What shows behind the open front door, in the cabinet's frame."""
    import bits
    from machines.ks10_racks_cards import bar, facing
    from machines.ks10_racks_ribbons import HEAP, LAYER, spot

    uv, rects = arts["live"]
    k = bits.Kit(uv, rects)
    f, rx = lay.FACE, lay.RX
    # the card cage: its box, the drawn boards, blower and foot
    x0, x1 = lay.CAGE
    foot, blow, _, top = lay.CAGE_Z
    y = f + 6
    for p, q in ((x0, x0 + 13), (x1 - 13, x1)):
        bar(k, p, q, y - 2, BACK, foot, top, "cage")
    bar(k, x0, x1, y - 2, y + 12, top - 9, top, "cage")
    bar(k, x0, x1, y - 3, y + 4, blow - 14, CARDS[2], "cage")
    bar(k, x0, x1, y - 2, y + 1, foot, foot + 5, "cage")
    facing(k, "f", x0, x1, CARDS[2], CARDS[3], lay.CARD_Y, "cards")
    for z in (707, 732):
        k.at(0, f + 86, z).tube([(2.4, x0 + 2), (2.4, x1 - 2)], "tin", "x", 5)
    cx = (x0 + x1) / 2 - 32
    k.at(cx, f + 150, 0).tube([(124, 102), (124, 212)], "blower", "z", 20)
    bar(k, cx + 40, x1 - 14, f + 26, f + 160, 102, 214, "blower")
    facing(k, "f", cx - 60, cx + 40, 134, 192, f + 25, "torin")
    # the heap of flat cables at its left side, and the two round console lines
    for i, (plug, way, _) in enumerate(HEAP):
        pts = [spot(*q) for q in way]
        if plug:
            x, z = lay.slot(plug[0]) + 7, plug[1]
            bar(k, x - 4, x + 4, f - 9, f + 6, z - 29, z + 29, "plugblue")
            pts[0], pts[1] = (x, z), (pts[1][0], z)
        _strips(k, pts, f - 2.5 - LAYER * i)
    x, t = lay.slot(18) + 6, 711
    k.at().wire([(x, f - 8, 318), (x, f - 30, 430), (x + 3, f - 30, 560), (x + 24, f - 24, 650), (x + 66, f - 10, 700), (x + 110, f - 4, t),
                 (lay.CAGE[1] + 14, f + 4, t), (lay.CAGE[1] + 44, f + 60, t + 8)], 4, "grey", 6)  # fmt: skip
    k.at().wire([(x + 2, f - 9, 330), (x + 60, f - 26, 350), (x + 104, f - 30, 384), (x + 128, f - 30, 450), (x + 120, f - 30, 530), (x + 104, f - 26, 580),
                 (x + 118, f - 24, 630), (x + 164, f - 14, 656), (lay.CAGE[1] + 16, f + 4, 650), (lay.CAGE[1] + 46, f + 50, 662)], 3.6, "grey", 6)  # fmt: skip
    # the option drawer: cast frame with three windows, the boards behind
    p, q, y0, y1, z0, z1 = lay.FRAME
    c = "ks_char"
    lo, hi = lay.WINDOW_Z
    edges = [p, *(rx + v for w in lay.WINDOWS for v in w), q]
    for a0, b0 in zip(edges[::2], edges[1::2], strict=True):
        bar(k, a0, b0, y0, y1, lo, hi, c)
    bar(k, p, q, y0, y1, z0, lo, c)
    bar(k, p, q, y0, y1, hi, z1, c)
    facing(k, "f", OPTIONS[0], OPTIONS[1], lo, hi, y1 + 22, "options")
    d0, d1, _, _, e0, e1 = lay.DRAWER
    bar(k, d0, d1, y1 + 23, BACK, e0, e1, "cage")
    # flat cables from the drawer up to the connector plate, and cables down the bay at the right
    for x, lean in ((-150, 34), (-62, 60), (-8, 52)):
        _strips(k, [(rx + x, z1 - 8), (rx + x + lean, z1 + 66), (rx + x + lean + 34, z1 + 262)], y1 + 40, 6)
    for i, (x, col) in enumerate(((232, "cord"), (250, "grey"), (268, "cord"), (216, "cord"))):
        k.at().wire(
            [(x, 170, 100), (x + 8 * (i % 2), 150 + 12 * i, 520), (x - 6, 160 + 14 * i, 900), (x + 4, 190, 1300)],
            6,
            col,
            5,
        )
    # walls and lid of the bays
    for x, s in ((-323, 1), (326, -1)):
        pts = [(x, 98, 128), (x, BACK, 128), (x, BACK, 1465), (x, 98, 1465)]
        n = k.at()._add(pts)
        k.poly([n + i for i in ((0, 1, 2, 3) if s > 0 else (3, 2, 1, 0))], "ks_char")
    n = k.at()._add([(-323, BACK, 93), (326, BACK, 93), (326, BACK, 1465), (-323, BACK, 1465)])
    k.poly([n, n + 1, n + 2, n + 3], "dkhole")
    return [k.make("fill_inside", pl.material("ks_live", "#ffffff", 0.6, tex=f"{a}/ks10_live.png"))]


def controls(cab, door, hinge):
    """The kit's "controls"; the lenses are found by their names, led_state and so on."""
    out = {}
    for n in LAMPS:
        obs = [o for o in cab if o.name.split(".")[0] == "led_" + n]
        co = [v.co for o in obs for v in o.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out["lamp_" + n] = {"of": "cabinet", "parts": obs, "at": middle, "on": RED}
    out["door_front"] = {
        "of": "cabinet",
        "parts": door,
        "at": hinge,
        "name": "Front door",
        "open": {"axis": (0, 0, 1), "deg": -110, "time": 1.4},
    }
    return out
