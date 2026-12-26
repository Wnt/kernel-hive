"""Printed matter inside the left bay of the PDP-7, all drawn: the wiring side of a mounting panel, FLIP CHIP boards, handle labels.
What each follows: pdp7.sources.md, "Inside"."""

import random

import inside_art as ia
from art import Image, ImageDraw
from machines import pdp7_inside_layout as lay

SIZE = (3072, 2752)
BOARD, TRACK = (156, 152, 110), (132, 128, 90)  # laminate, and the conductors that shine through it
TIN = (196, 188, 152)
SERIES = {"B": "hblue", "R": "hred", "W": "hwhite", "G": "hgreen"}
# colour, roughness, metalness
METALS = {
    "chromate": ((182, 156, 100), 0.4, 0.5), "goldplate": ((188, 163, 108), 0.36, 0.5), "endplate": ((132, 127, 119), 0.5, 0.4), "chromlow": ((146, 122, 76), 0.45, 0.5), "alu": ((186, 187, 184), 0.42, 0.5), "aludark": ((120, 122, 122), 0.5, 0.5),
    "tin": ((200, 200, 194), 0.35, 0.6), "solder": ((205, 207, 204), 0.35, 0.6), "pin": ((186, 186, 180), 0.35, 0.6), "steel": ((132, 134, 134), 0.45, 0.6), "chrome": ((214, 214, 212), 0.25, 0.8),
}  # fmt: skip
PLAIN = {
    "hblue": (42, 80, 148), "hred": (166, 32, 44), "hwhite": (222, 221, 212), "hgreen": (30, 112, 70), "edge": (150, 154, 112), "block": (38, 34, 32), "void": (14, 14, 15),
    "mica": (104, 22, 20), "discred": (198, 34, 32), "discorange": (196, 66, 34), "qyellow": (232, 196, 52), "qblack": (24, 24, 26), "resbrown": (110, 54, 34), "resblack": (28, 36, 44), "link": (112, 88, 62),
    "diode": (196, 160, 132), "band": (214, 112, 40), "flat": (112, 84, 54), "sleeve": (212, 206, 188), "lace": (60, 56, 48), "cable": (28, 28, 30), "doorblue": (88, 114, 132), "deep": (44, 46, 48),
    "wo": (206, 98, 34), "wr": (176, 34, 32), "wk": (30, 30, 32), "wb": (40, 68, 150), "wg": (38, 116, 66), "wy": (212, 180, 48), "ww": (206, 200, 184), "wbr": (104, 66, 40), "wgr": (126, 128, 128), "teal": (76, 128, 142),
    "filter": (92, 94, 88), "bake": (52, 32, 26), "trafo": (52, 50, 48),
}  # fmt: skip
YELLOW = ((214, 182, 44), (196, 164, 40), (226, 200, 74), (176, 146, 38))  # the processor of the Oslo machine is wired in yellow
OTHERS = ((150, 148, 140), (40, 40, 42), (206, 200, 184), (190, 80, 40))
BRIGHT = ((206, 208, 206), (178, 180, 178), (228, 229, 226))  # bare tinned wire of its memory


def canvas(w, h, bg, k):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, ImageDraw.Draw(im)


def wiring(p, rows, k=3.2):
    """The wiring side of mounting panel p from slot 1 to 32: connector blocks, pins, wires. The buses stand on top as real wires.
    As in the colour photograph of the open bay in Oslo: wires combed upright between the slots, in the memory bare and bright."""
    w, h = lay.PITCH * 32, lay.PANEL
    im, d = canvas(w, h, (44, 40, 36), k)
    r = random.Random(100 + p)
    memory = rows is None
    spots = []
    for low in range(2):
        mid = h * (0.75 if low else 0.25)
        for n in range(1, 33):
            for i in range(18):
                x, z = lay.pin(n, i)
                a, b = (x - lay.MX) * k, (mid - z) * k
                d.rectangle((a - 4, b - 3, a + 4, b + 3), fill=(28, 25, 23))
                if memory or rows[low][n - 1] or n % 3:
                    spots.append((a, b))
    for x in (0.5, 0.0):  # rows of the panel meet in a dark joint
        d.line((0, im.height * x, im.width, im.height * x), fill=(20, 18, 17), width=4)

    def line(path, ink, wide=2):
        d.line([(x + 1, y + 2) for x, y in path], fill=(18, 16, 14), width=wide + 1)
        d.line(path, fill=ink, width=wide)

    def tone(inks, dark=0.45):
        return ia.mix(r.choice(inks), (24, 20, 16), r.uniform(0, dark))

    for _ in range(420):  # short hops from pin to pin, beneath
        a = r.choice(spots)
        near = [q for q in r.sample(spots, 40) if abs(a[0] - q[0]) < 90 and abs(a[1] - q[1]) < 60]
        if near:
            line([a, near[0]], tone(BRIGHT if memory else (*YELLOW, *OTHERS, *OTHERS), 0.6))
    for n in range(33):  # upright runs in the lanes between the slots
        lane = n * lay.PITCH * k
        for _ in range(3 if memory else 17):
            x = lane + r.gauss(0, 7)
            y0, y1 = sorted((r.uniform(0, im.height), r.uniform(0, im.height)))
            if y1 - y0 < 60:
                continue
            line([(x - r.uniform(-9, 9), y0), (x, y0 + 9), (x + r.uniform(-3, 3), y1 - 9), (x + r.uniform(-9, 9), y1)], tone(OTHERS if memory or r.random() < 0.08 else YELLOW))
    if memory:  # each pin is jumped to its neighbour: rows of bright steps
        for low in range(2):
            for i in range(0, 18, 2):
                y = (h * (0.75 if low else 0.25) - lay.pin(1, i)[1]) * k
                for n in range(32):
                    if r.random() < 0.8:
                        x = (lay.pin(n + 1, 0)[0] - lay.MX) * k
                        line([(x, y + 3), (x + 9, y - 2), (x + 20, y - 3)], tone(BRIGHT, 0.3), 3)
    else:
        for y in (0.02, 0.5, 0.98):  # flat bundles along the panel
            for i in range(7):
                a, b = sorted((r.uniform(0, im.width), r.uniform(0, im.width)))
                v = y * im.height + (i - 3) * 2.4
                line([(a, v + 8), (a + 8, v), (b - 8, v + r.uniform(-3, 3)), (b, v + 8)], tone(YELLOW, 0.25))
    for a, b in spots:
        d.rectangle((a - 1.2, b - 2, a + 1.2, b + 2), fill=(204, 196, 160))
    return im


def board(h, seed, side, k, groups, hero=False, dim=0.0):
    """A FLIP CHIP board `h` high as it stands in the rack, handle side at the left, contacts at the right (component side)."""
    im, d = canvas(lay.LONG, h, BOARD, k)
    r = random.Random(seed)
    W, H = im.size
    ink = TRACK if side == "parts" else TIN
    x0 = W - 15.2 * k
    ends = []
    for g0, g1 in groups:  # 18 contacts a group and the conductors that fan out from them
        for i in range(18):
            y = (g0 + (g1 - g0) * (i + 0.5) / 18) * k
            f = (g1 - g0) / 18 * 0.32 * k
            d.rectangle((x0, y - f, W, y + f), fill=(112, 102, 70) if side == "parts" else (202, 170, 92))
            ends.append((x0, y))
    if side == "parts":
        d.rectangle((x0 - 1, 0, x0, H), fill=(118, 122, 84))
    wide = max(2, round(0.7 * k))
    for x, y in ends:  # straight out of the contacts, one short jog, then along the board to a hole
        a, step = x - r.uniform(4, 14) * k, r.choice((-1, 1)) * r.uniform(1, 6) * k
        b = min(max(y + step, 2 * k), H - 2 * k)
        c = max(12 * k, a - r.uniform(10, 72) * k)
        d.line([(x, y), (a, y), (a - abs(b - y), b), (min(c, a - abs(b - y)), b)], fill=ink, width=wide, joint="curve")
        d.ellipse((c - 1.1 * k, b - 1.1 * k, c + 1.1 * k, b + 1.1 * k), fill=ink)
    for _ in range(round(h * 0.5)):
        a, b = r.uniform(14, 96) * k, r.uniform(3, h - 3) * k
        c, e = a + r.uniform(-24, 24) * k, b + r.uniform(-18, 18) * k
        c, e = min(max(c, 12 * k), x0 - 4 * k), min(max(e, 2 * k), H - 2 * k)
        d.line([(a, b), (c, b), (c, e)], fill=ink, width=wide, joint="curve")
        for x, y in ((a, b), (c, e)):
            d.ellipse((x - 1.2 * k, y - 1.2 * k, x + 1.2 * k, y + 1.2 * k), fill=ink)
    if side == "parts" and not hero:
        small(d, r, h, k)
    if side == "solder" and hero:
        for name, spots in lay.B210.items():  # joints under the two ends of every part
            for px, py in spots:
                y, x = (px - lay.BX) * lay.BS * k, W - (py - lay.BY) * lay.BS * k
                a, b = (0, 4.4) if name.endswith("_h") else (4.4, 0)
                for s in (-1, 1):
                    c, e = x + s * a * k, y + s * b * k
                    d.ellipse((c - k, e - k, c + k, e + k), fill=(196, 194, 180))
    if dim:  # it stands in a deep row: less light toward the contacts
        fade = Image.linear_gradient("L").rotate(-90, expand=True).resize(im.size)
        im = Image.composite(
            im, Image.new("RGB", im.size, (12, 12, 11)), fade.point(lambda v: round(255 * (1 - dim * (1 - v / 255))))
        )
    return im


def small(d, r, h, k):
    """Drawn parts of the boards that stay in the rack: same kinds as on the B210."""
    for _ in range(round(h * 0.95)):
        x, y = r.uniform(16, 104) * k, r.uniform(5, h - 5) * k
        kind = r.random()
        along = r.random() < 0.6
        a, b = ((4.4, 1.4) if along else (1.4, 4.4)) if kind < 0.72 else (2.4, 2.4)
        c = (
            PLAIN["resbrown"]
            if kind < 0.4
            else PLAIN["mica"]
            if kind < 0.62
            else PLAIN["diode"]
            if kind < 0.72
            else PLAIN["qblack"]
        )
        box = (x - a * k, y - b * k, x + a * k, y + b * k)
        d.rectangle([v + k * 0.7 for v in box], fill=(70, 74, 50))
        if kind >= 0.72:
            d.ellipse(box, fill=c)
            d.ellipse(
                [x - 1.5 * k, y - 1.5 * k, x + 1.5 * k, y + 1.5 * k],
                fill=PLAIN["qyellow"] if kind < 0.86 else (60, 60, 62),
            )
            continue
        d.rectangle(box, fill=c)
        for q in (-0.5, 0, 0.5):
            e = (
                (x + q * a * k, y - b * k, x + q * a * k, y + b * k)
                if along
                else (x - a * k, y + q * b * k, x + a * k, y + q * b * k)
            )
            d.line(e, fill=(206, 120, 56), width=max(1, round(0.5 * k)))


def matrix(k=3.0):
    """Memory selector matrix board: rows of diodes. Drawn along its outline's box, wide edge at the top."""
    im, d = canvas(184, 225, BOARD, k)
    r = random.Random(601)
    for i in range(16):
        y = (18 + i * 10.4) * k
        d.line((26 * k, y, 158 * k, y), fill=TRACK, width=3)
        for j in range(16):
            x = (28 + j * 8.4) * k
            d.rectangle((x - 1.1 * k, y - 3.6 * k, x + 1.1 * k, y + 3.6 * k), fill=(48, 40, 40))
            d.rectangle((x - 1.1 * k, y - 3.0 * k, x + 1.1 * k, y - 2.2 * k), fill=(206, 200, 184))
            if r.random() < 0.3:
                d.line((x, y, x + 8 * k, y + 5 * k), fill=TRACK, width=2)
    for a, b, y0, y1 in ((3, 88, 0, 13), (96, 181, 0, 13), (53, 131, 212, 225)):
        for i in range(18):
            x = (a + (b - a) * (i + 0.5) / 18) * k
            d.rectangle((x - 1.4 * k, y0 * k, x + 1.4 * k, y1 * k), fill=(196, 164, 90))
    return im


def label(name, k=13):
    """Type number on the flag of a handle."""
    ground = PLAIN[SERIES[name[0]]]
    im = Image.new("RGB", (round(11.4 * k), round(4.4 * k)), ground)
    ink = (40, 40, 42) if name[0] == "W" else (226, 222, 214)
    t = ia.tight(name, 2.6 * k * 1.35, ink, "Helvetica:bold", 9.6 * k)
    im.paste(t, ((im.width - t.width) // 2, (im.height - t.height) // 2), t)
    return im


def socket(k=6):
    """Mating face of an 18-pin row, as on the leads of the memory stack."""
    im, d = canvas(60, 9, PLAIN["block"], k)
    for i in range(18):
        for y in (2.8, 6.2):
            x = 3.4 + i * 3.13
            d.rectangle(((x - 0.7) * k, (y - 0.7) * k, (x + 0.7) * k, (y + 0.7) * k), fill=(196, 176, 120))
    return im


def sockets(k=1.5):
    """The module side of a mounting panel where slots stand empty: two rows of connector blocks for eight modules each."""
    im, d = canvas(lay.PITCH * 32, lay.PANEL - 10, (20, 18, 18), k)
    for low in range(2):
        for n in range(32):
            x, y = (n + 0.5) * lay.PITCH, (low + 0.5) * (lay.PANEL - 10) / 2
            d.rectangle(
                ((x - 6.4) * k, (y - 29.5) * k, (x + 6.4) * k, (y + 29.5) * k),
                fill=PLAIN["block"],
                outline=(56, 50, 46),
            )
            d.rectangle(((x - 1.4) * k, (y - 28) * k, (x + 1.4) * k, (y + 28) * k), fill=(10, 9, 9))
            for i in range(18):
                z = y - 27 + i * 3.18
                d.line(((x + 1.4) * k, z * k, (x + 2.6) * k, z * k), fill=(170, 148, 84), width=2)
    return im


def ribbon(k=4):
    """A length of flat cable: conductors in brown insulation."""
    im, d = canvas(30, 42, PLAIN["flat"], k)
    for i in range(18):
        y = (i + 0.5) * 42 / 18 * k
        d.line((0, y, im.width, y), fill=(140, 108, 74), width=4)
        d.line((0, y + 5, im.width, y + 5), fill=(74, 54, 36), width=2)
    return im


def mesh(w, h, k, ground, line, step):
    im, d = canvas(w, h, ground, k)
    for i in range(int(w / step) + 1):
        d.line((i * step * k, 0, i * step * k, im.height), fill=line, width=1)
    for i in range(int(h / step) + 1):
        d.line((0, i * step * k, im.width, i * step * k), fill=line, width=1)
    return im


def types():
    seen = {t for table in (lay.MEMORY, lay.PROCESSOR) for _, _, r in table.values() for t in r if t}
    return sorted(seen - set(lay.CABLED) | {"B210"})


def draw(a):
    p = lay.PROCESSOR
    s = ((1.0, 61.0),)
    groups = [tuple((v - lay.BX) * lay.BS for v in g) for g in lay.FINGERS]
    pics = [
        ("wires_a", wiring(4, (p["A"][2], p["B"][2]))), ("wires_b", wiring(5, (p["K"][2], p["L"][2]))), ("wires_m", wiring(0, None)),
        ("b210_parts", board(lay.DOUBLE, 210, "parts", 8, groups, hero=True)), ("b210_solder", board(lay.DOUBLE, 210, "solder", 8, groups, hero=True).transpose(Image.FLIP_LEFT_RIGHT)),
        *((f"parts_{i}", board(lay.SINGLE, 300 + i, "parts", 4, s, dim=0.75)) for i in range(3)), ("solder_0", board(lay.SINGLE, 310, "solder", 4, s, dim=0.75).transpose(Image.FLIP_LEFT_RIGHT)),
        ("matrix", matrix()), ("socket", socket()), ("sockets", sockets()), ("ribbon", ribbon()), ("grille", mesh(430, 104, 2, (30, 30, 31), (74, 76, 76), 3.0)),
        *((f"t_{t}", label(t)) for t in types()),
    ]  # fmt: skip
    uv, rects = ia.pack(pics, f"{a}/pdp7_inside.png", SIZE, PLAIN | {n: c for n, (c, _, _) in METALS.items()})
    shine = Image.new("RGB", (SIZE[0] // 4, SIZE[1] // 4), (255, 142, 0))  # green roughness, blue metalness
    d = ImageDraw.Draw(shine)
    for n, (_, rough, metal) in METALS.items():
        x, y = uv[n][0] * shine.width, (1 - uv[n][1]) * shine.height
        d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=(255, round(rough * 255), round(metal * 255)))
    for n, rough in {"b210_parts": 0.4, "b210_solder": 0.35}.items():
        u0, v0, u1, v1 = rects[n][0]
        d.rectangle(
            (u0 * shine.width, (1 - v1) * shine.height, u1 * shine.width, (1 - v0) * shine.height),
            fill=(255, round(rough * 255), 0),
        )
    shine.save(f"{a}/pdp7_inside_shine.png")
    return {"uv": uv, "rects": rects}
