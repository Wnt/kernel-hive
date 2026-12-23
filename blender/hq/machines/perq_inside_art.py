"""Pictures for the inside of the PERQ cabinet: boards, chip tops, labels. Drawn from perq_boards and perq_layout."""

import math
import random

import art
import inside_art as ia

from machines import perq_art as print_art
from machines import perq_boards as pb
from machines import perq_layout as lay

K = 2.6  # pixels a millimetre on the big boards
SILK = (206, 212, 204)
COLOURS = {
    "teal": (62, 128, 132), "ceramic": (96, 88, 82), "tan": (216, 156, 66), "tanlead": (176, 178, 172), "bluecap": (112, 158, 196), "sipblue": (52, 66, 168),
    "sipblack": (22, 22, 25), "cer": (150, 206, 196), "bodge": (196, 44, 70), "brownres": (150, 92, 60), "choke": (222, 186, 48), "header": (40, 74, 170),
    "ejwhite": (222, 216, 200), "ejgreen": (74, 124, 62), "ejred": (190, 42, 34), "ejblack": (28, 28, 30), "alu": (196, 194, 186), "aludark": (132, 132, 128),
    "ribbongrey": (152, 155, 160), "latchgrey": (206, 200, 186), "wirepin": (196, 146, 62), "slot": (26, 26, 28), "cast": (188, 188, 191), "castdark": (128, 128, 136),
    "belt": (26, 27, 30), "yellow": (236, 212, 40), "copper": (170, 104, 56), "purple": (92, 64, 140), "worange": (226, 84, 40), "wgrey": (140, 144, 150), "wbrown": (104, 66, 46),
    "leg": (152, 152, 147), "platter": (96, 58, 42), "hub": (134, 110, 74), "hubdark": (92, 72, 46), "motor": (78, 98, 116), "relay": (176, 182, 170), "molex": (216, 212, 196),
    "danger": (138, 126, 113), "boxblack": (26, 26, 27), "guide": (30, 30, 32), "knob": (222, 216, 200), "heatpurple": (92, 82, 112), "discbrown": (160, 92, 50), "mounts": (22, 22, 23),
    "zincplate": (150, 142, 112), "wtie": (222, 218, 206), "dieboard": (30, 92, 48), "boardgreen": (46, 78, 52), "brownpaint": (99, 81, 71), "gold2": (200, 162, 84),
}  # fmt: skip


def two_ends(n, w, way, u, v):
    """(u, v) of every pin of a chip."""
    for i in range(n // 2):
        a = (i - (n / 2 - 1) / 2) * 2.54
        for s in (-1, 1):
            b = s * w * 1.27
            yield (u + b, v + a) if way == "v" else (u + a, v + b)


def outline(name):
    """Corners of a board, from the lower front corner back along the lower edge, then along the front edge down."""
    pts = [(0, 0), *reversed(lay.END), (lay.BW, 383.8), (lay.BW, 0)]
    for a, b in reversed(lay.NOTCH[name]):
        pts += [(b, 0), (b, lay.DEEP), (a, lay.DEEP), (a, 0)]
    return pts


def tracks(b, seed, colour):
    """Bundles of tracks: mostly along the chip rows, with steps, as the boards have them."""
    r = random.Random(seed)
    w, h = b.im.size
    for _ in range(200):
        x, y, lanes = r.randrange(w), r.randrange(h), r.randint(2, 7)
        a, c, d = r.randint(30, 190), r.randint(30, 170), r.choice((-1, 1)) * r.randint(8, 40)
        tint, flat = ia.mix(b.mask, colour, r.uniform(0.3, 0.62)), r.random() < 0.55
        for i in range(lanes):
            o = i * 4
            p = [(0, o), (a, o), (a + abs(d), o + d), (a + abs(d) + c, o + d)]
            b.d.line([(x + q, y + s) if flat else (x + s, y + q) for q, s in p], fill=tint, width=1)


def fingers(b, name, rear):
    for _, mid, n in lay.JACKS[name]:
        for i in range(n):
            b.rect(5.2, mid + (i - (n - 1) / 2) * 2.54, 9.4, 1.7, fill=ia.GOLD)
    for mid, n in lay.BACK_GROUPS:
        for i in range(n):
            b.rect(388.4, mid + (i - (n - 1) / 2) * 2.54, 9.0, 1.7, fill=ia.GOLD)
    for v in (386.5, 390):
        for u in (139.5, 143, 147, 151, 159.5, 163):
            b.dot(v, u, 0.75, ia.PAD)


def board(name, rear=False):
    """One face of a board as it stands in the cage: `v` to the right, `u` up; the rear one is seen from the disk side."""
    h, w = lay.BW, lay.BD

    def px(v, u):
        return ((w - v) if rear else v) * K, (h - u) * K

    b = ia.Board(w, h, lay.MASK[name], px, 5 + rear, lay.TRACE[name], K)
    tracks(b, name + str(rear), lay.TRACE[name])
    if name == "iob":
        b.rect(6.5, h / 2, 13, h, fill=lay.STRIP[name])
    fingers(b, name, rear)
    seen = name != "iob"
    for n, wide, way, kind, places in pb.CHIPS[name]:
        lx, ly = (n * 1.27 - 1.5, wide * 2.54 - 3.2)[:: 1 if way == "v" else -1]
        for u, v in places:
            if (kind == "-" and not rear) or (rear and seen):
                b.rect(v, u, lx, ly, outline=SILK, width=1)
            for pu, pv in two_ends(n, wide, way, u, v):
                b.dot(pv, pu, 0.8, ia.PAD if not rear else (206, 208, 204))
    for kind, along in (("tan", True), ("bluev", True), ("blue", False)):
        for u, v in pb.SMALL[name][kind]:
            along = kind == "tan" or kind == "blue"
            for s in (-1, 1):
                b.dot(*((v, u + s * 2.5) if along else (v + s * 2.5, u)), 0.75, ia.PAD)
            if not rear and seen:
                x0, y0 = b.px(v, u)
                a, c = (2.4, 4.4) if along else (4.4, 2.4)
                b.d.rounded_rectangle((x0 - a * K, y0 - c * K, x0 + a * K, y0 + c * K), 2.2 * K, outline=SILK, width=1)
    r = random.Random(name)
    for _ in range(260):
        b.dot(r.uniform(38, 368), r.uniform(4, 300), 0.6, ia.mix(b.mask, SILK, 0.8))
    for v in (sum(q) / 2 for q in lay.BARS):
        for u in lay.RIVETS:
            b.dot(v, u, 3.0, (190, 190, 184), (90, 90, 88) if rear else None)
    if rear:
        if seen:
            for v in (sum(q) / 2 for q in lay.BARS):
                b.rect(v, h / 2, 11, 296, outline=SILK, width=2)
            b.word(376.5, h * 0.5, "SOLDER SIDE", 3.4, 90, SILK)
            if name == "mem":
                b.word(25.8, 238, "THREE RIVERS COMPUTER", 3.2, -90, SILK)
                b.word(25.8, 160, "PRQ-SK2-MEG-B", 3.2, -90, SILK)
        return b.im
    if name == "cpu":
        for s, mid, n in lay.JACKS[name]:
            b.word(17.5, mid, s, 3.2, 0, SILK)
            for i in range(0, n, 5):
                b.word(14.6, mid + (n / 2 - i) * 2.54 - 1.3, str(50 - 2 * i), 1.8, 0, SILK, "Arial")
        b.word(16.4, 272, "PRQ-PCB-CPU-D", 3.6, 90, (96, 156, 122))
        mark(b, 6.4, 272, 24)
        b.word(368.5, 195, "COMPONENT SIDE", 3.0, 90, SILK)
    elif name == "mem":
        b.word(9.0, 151, "THREE RIVERS COMPUTER", 5.0, 90, (70, 150, 104))
        b.word(16.6, 153, "PRQ-PCB-MEG-B-1", 2.6, 90, (70, 150, 104))
        b.word(217, 45.5, "COMPONENT SIDE", 3.2, 0, SILK)
        for i, s in enumerate(
            (
                "RAS 1-H",
                "RAS 0-H",
                "CAS H",
                "H ST CL",
                "CLK 66",
                "INC D-A",
                "H REQ-H",
                "BONS-CO",
                "CLK 0",
                "CK VFI",
                "BLANK",
            )
        ):
            b.word(14.4, 88 - i * 2.54, s, 1.8, 0, SILK, "Arial")
    else:
        b.word(8, 25, "PRQ-PCB-IOB", 2.8, 90, (150, 100, 70))
        for s, mid in (("JB", 171), ("JA", 247)):
            b.word(18.5, mid, s, 2.8, 0, SILK)
        b.word(366, 152, "45-81", 3.0, 90, SILK)
    return b.im


def mark(b, v, u, mm):
    """The Three Rivers mark with its name, in the ink of the board."""
    p = print_art.rivers(round(mm * K * 2), (96, 156, 122))
    p = p.resize((round(mm * K), round(mm * K * p.height / p.width)), art.Image.LANCZOS).rotate(90, expand=True)
    x, y = b.px(v, u)
    b.im.paste(p, (round(x - p.width / 2), round(y - p.height / 2)), p)


def hand(s, w, h, k):
    """Name written by hand on a coded chip with a white paint marker."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), COLOURS["ceramic"])
    t = art.text(s, "Marker Felt", h * k * 0.9, (236, 236, 230), 1)
    f = min(w * k * 0.84 / t.width, h * k * 0.74 / t.height)
    t = t.resize((round(t.width * f), round(t.height * f)), art.Image.LANCZOS)
    im.paste(t, ((im.width - t.width) // 2, (im.height - t.height) // 2), t)
    return im


def tops():
    """Tops of all chip types: (pins, width, type) -> picture, printed along the chip."""
    out = {}
    for name, rows in pb.CHIPS.items():
        for n, wide, _, kind, _ in rows:
            tag = kind if (name, kind) != ("mem", "ram") else "memram"
            if kind == "-" or (n, wide, tag) in out:
                continue
            w, h = n * 1.27 - 0.6, wide * 2.54 - 1.5
            text = lay.MEMRAM if tag == "memram" else lay.LINES.get(kind)
            if text is None:
                out[n, wide, tag] = hand(kind, w, h, 8)
                continue
            body = COLOURS["ceramic"] if kind in lay.CERAMICS else (46, 46, 48)
            im = art.Image.new("RGB", (round(w * 8), round(h * 8)), body)
            d = art.ImageDraw.Draw(im)
            d.rectangle((0, 0, im.width - 1, im.height - 1), outline=ia.mix(body, (255, 255, 255), 0.12))
            d.ellipse((4, im.height / 2 - 7, 18, im.height / 2 + 7), fill=ia.mix(body, (0, 0, 0), 0.5))
            ink = (190, 190, 186) if kind != "AM93422" else (206, 206, 214)
            size = min(h * 8 * 0.62 / len(text), 21)
            x0 = im.width * (0.36 if kind in ("AM2910", "AM93422") else 0.2)
            for i, s in enumerate(text if not kind.startswith("EPROM") else ()):
                t = ia.tight(s, size, ink, "Helvetica", im.width - x0 - 8)
                im.paste(t, (round(x0), round(im.height / 2 + (i - len(text) / 2) * size * 1.18)), t)
            if kind in ("AM2910", "AM93422"):  # the maker's square arrow
                q, c = min(im.height * 0.62, 62), (138, 148, 188)
                x, y = 26, im.height / 2 - q / 2
                e = q / 6
                d.line([(x, y + e), (x + q - e, y + e), (x + q - e, y + q)], fill=c, width=round(e * 1.6))
                d.line(
                    [(x + e, y + 2.6 * e), (x + e, y + q - e), (x + 3.4 * e, y + q - e)], fill=c, width=round(e * 1.6)
                )
                d.line([(x + e, y + q - e), (x + q - e, y + e)], fill=c, width=round(e * 1.6))
            if kind.startswith("EPROM"):
                d.ellipse((im.width * 0.42, im.height * 0.2, im.width * 0.8, im.height * 0.8), fill=(232, 228, 204))
                d.rectangle((0, 0, im.width * 0.34, im.height), fill=ia.mix(body, (0, 0, 0), 0.2))
                for i, s in enumerate(text):
                    t = ia.tight(s, 15, ink)
                    im.paste(t, (18, 26 + i * 20), t)
            out[n, wide, tag] = im
    return out


# --- labels, disk boards, backplane --------------------------------------------------------------------------------------


def label(w, h, k, bg, rows, spec="Helvetica:bold", border=None):
    """rows: (text, middle x, middle y, capital height, ink) in millimetres."""
    im, d = ia.sheet(w, h, k, bg)
    if border:
        d.rectangle((k * 0.6, k * 0.6, w * k - k * 0.6, h * k - k * 0.6), outline=border, width=max(2, round(k * 0.4)))
    for s, x, y, mm, ink in rows:
        t = ia.tight(s, mm * k * 1.38, ink, spec, w * k * 0.96)
        im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)
    return im


def slot_strip():
    """Coloured strip on the front of the cage, read from the front: one field for each slot."""
    k, w, h = 9, 158, 14
    im, d = ia.sheet(w, h, k, (226, 224, 214))
    ink = (40, 40, 42)
    fields = (
        ("CPU OPTION", (24, 62, 104)),
        ("CPU", (226, 224, 214)),
        ("MEM", (92, 146, 78)),
        ("IOB", (206, 52, 40)),
        ("IOB OPTION", (238, 216, 40)),
    )
    for i, (s, c) in enumerate(fields):
        x = 7.7 + 27.4 * (i - 0.28)
        d.rectangle((x * k, 1 * k, (x + 27.4) * k, 13 * k), fill=c)
        for j, q in enumerate(s.split()):
            many = len(s.split()) > 1
            t = ia.tight(q, (3.0 if many else 5.4) * k, ink if i else (200, 206, 214), "Helvetica")
            im.paste(
                t, (round((x + 13.7) * k - t.width / 2), round((7 + (j - 0.5) * 4.4 * many) * k - t.height / 2)), t
            )
    x = 7.7 + 27.4 * 4.72
    t = ia.tight("COMPONENT", 2.3 * k, ink, "Helvetica")
    im.paste(t, (round((x + 2) * k), round(5.8 * k)), t)
    for y in (3.4, 10.8):
        d.line(((x + 1.5) * k, y * k, (x + 17) * k, y * k), fill=ink, width=5)
        d.polygon([((x + 19) * k, y * k), ((x + 15.6) * k, (y - 1.3) * k), ((x + 15.6) * k, (y + 1.3) * k)], fill=ink)
    return im


def ribbon(every=0, k=6, w=64):
    """Flat cable, 50 wires, the first one marked, or one in `every`; w across."""
    im, d = ia.sheet(40, w, k, (138, 141, 147))
    for i in range(50):
        y = (i + 0.5) * w / 50 * k
        d.rectangle(
            (0, y - 0.3 * k, 40 * k, y + 0.36 * k),
            fill=(170, 60, 66) if i == 0 or (every and i % every == 0) else (166, 169, 174),
        )
    return im


def caution_ring(k=6, r=33):
    """Yellow disc of the damper is plain metal in the Three Rivers machine; this is the ring at the motor pulley."""
    n = round(2 * r * k)
    im = art.Image.new("RGB", (n, n), COLOURS["yellow"])
    f = art.font("Helvetica:bold", 5.4 * k)
    words, a = "ROTATE THIS DIRECTION ONLY", math.radians(215)
    for c in words:
        g = art.Image.new("RGBA", (9 * k, 9 * k), (0, 0, 0, 0))
        art.ImageDraw.Draw(g).text((4.5 * k, 4.5 * k), c, font=f, fill=(24, 24, 20, 255), anchor="mm")
        g = g.rotate(-math.degrees(a) - 90, resample=art.Image.BICUBIC)
        x, y = n / 2 + math.cos(a) * 26 * k, n / 2 + math.sin(a) * 26 * k
        im.paste(g, (round(x - 4.5 * k), round(y - 4.5 * k)), g)
        a += math.radians(3.2 + 9.2 * f.getlength(c) / f.getlength("O"))
    return im


def disk_board(w, h, seed, mask, copper, solder):
    """Logic board of the disk: parts side with chip rows (the chips are parts), or a solder side with its tracks."""
    k = 2.2
    b = ia.Board(w, h, mask, lambda x, y: (x * k, y * k), seed, copper, k)
    r = random.Random(seed)
    for _ in range(70 if solder else 40):
        x, y, a = r.uniform(4, w * 0.7), r.uniform(4, h - 12), r.uniform(10, w * 0.4)
        for i in range(r.randint(1, 4)):
            q = [(x, y + i * 1.5), (x + a, y + i * 1.5), (x + a, y + i * 1.5 + r.uniform(-9, 9))]
            b.d.line([b.px(*p) for p in q], fill=ia.mix(mask, copper, 0.75), width=3 if solder else 2)
    if solder:
        for j in range(max(1, int(h / 21))):
            for i in range(max(1, int(w / 27))):
                if r.random() < 0.86:
                    for q in range(7):
                        for s in (0, 7.62):
                            b.dot(8 + i * 27 + q * 2.54, 8 + j * 21 + s, 0.8, (210, 212, 204))
        b.rect(w / 2, h / 2, w - 4, h - 4, outline=ia.mix(mask, copper, 0.6), width=3)
    return b.im


def rear_field(k=5):
    """Upper field of the backplane as seen from behind, 184 mm wide and 302 high: bus lines, slot names, studs."""
    w, h = 184, 302
    im, d = ia.sheet(w, h, k, (46, 78, 52))
    top = lay.BASE + 300.0 - 188.0  # z of the field's lower edge is 188
    d.polygon([(0, 0), (22 * k, 0), (22 * k, 120 * k), (52 * k, 152 * k), (0, 206 * k)], fill=(34, 62, 44))
    d.polygon([(150 * k, 156 * k), (w * k, 156 * k), (w * k, 176 * k), (120 * k, 176 * k)], fill=(30, 58, 60))
    names = (
        ("ioopt", "J8", "I/O OPTION"),
        ("iob", "J9", "I/O"),
        ("mem", "J10", "MEM"),
        ("cpu", "J11", "CPU"),
        ("cpuopt", "J12", "CPU OPTION"),
    )
    spec = "Futura:medium"
    for mid, _ in lay.BACK_GROUPS:
        z0, z1 = lay.BASE + mid - 65, lay.BASE + mid + 65
        for q in lay.BUS:
            y = (h - (z0 + (z1 - z0) * q - 188)) * k
            d.line((40 * k, y, 172 * k, y), fill=SILK, width=3)
    for slot, j, s in names:
        x = 166 - lay.SLOT[slot]
        t = ia.tight(j, 5.0 * k, SILK, spec)
        im.paste(t, (round((x - 5) * k), round((h - top - 11) * k)), t)
        t = ia.tight(s, 4.2 * k, SILK, spec, 25 * k).rotate(-90, expand=True)
        im.paste(t, (round((x + 9) * k), round((h - top + 4) * k)), t)
    ys = (h - (lay.BASE + 151 - 188)) * k
    for a, b in ((0, 1), (2, 3)):
        xa, xb = (166 - lay.STUDS[a]) * k, (166 - lay.STUDS[b]) * k
        d.line((xa, ys, xb, ys), fill=SILK, width=3)
        for x in (xa, xb):
            d.ellipse((x - 6 * k, ys - 6 * k, x + 6 * k, ys + 6 * k), fill=(46, 78, 52), outline=SILK, width=4)
        t = ia.tight("+5", 5 * k, SILK, spec)
        d.rectangle(((xa + xb) / 2 - 5 * k, ys - 3 * k, (xa + xb) / 2 + 5 * k, ys + 3 * k), fill=(46, 78, 52))
        im.paste(t, (round((xa + xb) / 2 - t.width / 2), round(ys - t.height / 2)), t)
    for s, x, y in (
        ("GND", 16, 78),
        ("GND", 24, 170),
        ("GND", 24, 214),
        ("+12", 23, 240),
        ("+55", 23, 282),
        ("-12", 118, 274),
    ):
        t = ia.tight(s, 4.4 * k, SILK, spec)
        im.paste(t, (round(x * k - t.width / 2), round(y * k)), t)
        if s[0] in "+-":
            d.ellipse(((x - 8) * k, (y - 2.5) * k, (x + 8) * k, (y + 8.5) * k), outline=SILK, width=3)
    d.rectangle((6 * k, 100 * k, 11 * k, 112 * k), fill=(224, 204, 60))
    return im


def danger(k=5):
    """Face of the box with the relays, 84 x 200 mm; the words are read in the video frame."""
    ink, bg = (206, 196, 170), COLOURS["danger"]
    rows = [("DANGER !", 42, 92, 7.6, ink)]
    text = (
        "HAZARDOUS VOLTAGES",
        "PRESENT WHEN UNIT IS",
        "PLUGGED INTO OUTLET",
        "DISCONNECT LINE CORD",
        "BEFORE SERVICING",
        "REFER TO SERVICE MANUAL",
    )
    rows += [(s, 42, 111 + i * 6.4, 3.0, ink) for i, s in enumerate(text)]
    im = label(84, 200, k, bg, rows, "Futura:medium")
    d = art.ImageDraw.Draw(im)
    for y in (84, 100):
        d.line((9 * k, y * k, 75 * k, y * k), fill=ink, width=5)
    p = print_art.rivers(240, ink)
    p = p.resize((22 * k, round(22 * k * p.height / p.width)), art.Image.LANCZOS)
    im.paste(p, (31 * k, 40 * k), p)
    d.rounded_rectangle((29 * k, 14 * k, 55 * k, 22 * k), 2 * k, outline=ink, width=3)
    return im


def tiles(a):
    """Galvanised tile, and one with small round holes for the perforated sheets; both repeat every 150 mm."""
    ia.zinc(f"{a}/perq_zinc.png")
    im = art.Image.new("RGB", (384, 384), (240, 240, 240))
    d = art.ImageDraw.Draw(im)
    n = 32
    p = 384 / n
    for j in range(n):
        for i in range(n):
            x, y = (i + 0.5 * (j % 2) + 0.25) * p, (j + 0.5) * p
            d.ellipse((x - 3.4, y - 3.4, x + 3.4, y + 3.4), fill=(36, 36, 36))
    im.save(f"{a}/perq_perf.png")
    smoke = art.Image.new("RGBA", (16, 16), (20, 15, 13, 226))
    smoke.save(f"{a}/perq_smoke.png")


def artwork(a):
    tiles(a)
    grey, dark = (226, 224, 214), (34, 34, 36)
    names = {}
    pics = []
    for i, (key, im) in enumerate(tops().items()):
        names["/".join(map(str, key))] = f"top{i}"
        pics.append((f"top{i}", im))
    yellow, orange = COLOURS["yellow"], (232, 146, 48)
    pics += [
        ("strip", slot_strip()), ("ribbon", ribbon()), ("ribbonred", ribbon(5)), ("ring", caution_ring()), ("danger", danger()),
        ("hot", label(120, 34, 6, orange, [("DANGER", 60, 7, 7, (150, 40, 24)), ("SWITCHING POWER SUPPLY BELOW THIS", 60, 18, 3.6, (150, 40, 24)), ("COVER HAS HAZARDOUS VOLTAGES", 60, 25.5, 3.6, (150, 40, 24))])),
        ("right", label(14, 74, 9, grey, [])), ("left", label(14, 74, 9, grey, [])),
        ("ja", label(8, 62, 9, grey, [])), ("jb", label(8, 62, 9, grey, [])),
        ("lock", label(43, 42, 9, yellow, [(s, 21.5, 5 + 6.2 * i, 3.1, dark) for i, s in enumerate(("CAUTION", "LOCKING SCREW", "SHOULD BE", "REMOVED BEFORE", "ENERGIZING AC MOTOR", "AND INSTALLED"))]).transpose(art.Image.ROTATE_180)),
        ("cover", label(76, 34, 9, yellow, [("CAUTION", 38, 5, 3.4, dark), ("DISK COVER MUST NOT BE OPENED IN", 38, 12, 2.6, dark), ("THE FIELD. ACCESS TO THE DISK,", 38, 17, 2.6, dark), ("HEAD AND ACTUATOR MUST BE DONE", 38, 22, 2.6, dark), ("UNDER CLASS 100 CLEAN ENVIRONMENT", 38, 27, 2.6, dark)])),
        ("rating", label(27, 50, 9, (206, 206, 204), [("Shugart Associates", 13.5, 7, 2.4, dark), ("Model No. 4008", 13.5, 15, 2.4, dark), ("Volt      Freq", 13.5, 24, 2.2, dark)], border=(120, 120, 120))),
        ("osc8M", label(20.8, 33, 9, (208, 208, 202), [("CRYSTAL OSCILLATOR", 10.4, 6, 1.7, dark), ("M1100-8M", 10.4, 14, 2.4, dark), ("4981", 10.4, 21, 2.6, dark)], border=(150, 150, 146))),
        ("osc2.4576M", label(20.8, 33, 9, (208, 208, 202), [("CRYSTAL OSCILLATOR", 10.4, 6, 1.7, dark), ("M1100-2.4576M", 10.4, 14, 2.2, dark), ("4981", 10.4, 21, 2.6, dark)], border=(150, 150, 146))),
        ("osc60.4738 MHz", label(20.8, 33, 9, (176, 176, 174), [("CRYSTAL OSC.", 10.4, 6, 2.0, dark), ("60.4738 MHz", 10.4, 14, 2.2, dark)], border=(130, 130, 128))),
        ("starter", label(100, 34, 6, (28, 28, 30), [("MEPCO/ELECTRA", 52, 11, 3.4, (180, 180, 176)), ("DANGER HIGH VOLTAGE", 52, 20, 3.0, (180, 180, 176))])),
        ("silver", label(44, 38, 7, (196, 198, 200), [("TE-1135.5", 22, 9, 4.2, dark), ("140-12 D.C.", 22, 17, 4.2, dark)])),
    ]  # fmt: skip
    for n, s in (
        ("right", "RIGHT SIDE"),
        ("left", "LEFT SIDE"),
        ("ja", "UP  <->  I/O BOARD JA"),
        ("jb", "UP  <->  I/O BOARD JB"),
    ):
        im = dict(pics)[n]
        t = ia.tight(s, im.width * 0.62, dark, "Helvetica", im.height * 0.9).rotate(-90, expand=True)
        im.paste(t, ((im.width - t.width) // 2, (im.height - t.height) // 2), t)
    uv, rects = ia.pack(pics, f"{a}/perq_inside.png", (4096, 1664), COLOURS)
    at = art.Atlas(3120, 2080, bg=(30, 60, 44, 255), pad=5)
    out = {}
    for n in ("cpu", "mem", "iob"):
        out[n] = at.add(board(n))
    for n in ("cpu", "mem", "iob"):  # the solder sides are seen less closely
        im = board(n, True)
        out[n + "_rear"] = at.add(im.resize((round(im.width * 0.72), round(im.height * 0.72)), art.Image.LANCZOS))
    out["rear_field"] = at.add(rear_field().resize((560, 919), art.Image.LANCZOS))
    s = lay.LOGIC
    size = {n: (s[n][2] - s[n][0], s[n][3] - s[n][1]) for n in s}
    size["act"] = (lay.ACTUATOR[2] - lay.ACTUATOR[0], lay.ACTUATOR[3] - lay.ACTUATOR[1])
    look = {
        "mid": ((62, 84, 34), (150, 170, 70), True),
        "right": ((22, 82, 40), (78, 160, 110), True),
        "left": ((56, 80, 70), (120, 132, 112), False),
        "act": ((34, 78, 56), (170, 176, 160), False),
    }
    for i, n in enumerate(look):
        mask, copper, solder = look[n]
        out[n] = at.add(disk_board(*size[n], 31 + i, mask, copper, solder))
    r = at.add(art.Image.new("RGB", (18, 18), (112, 108, 70)))
    out["edge"] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/perq_inboards.png")
    return {"in_uv": uv, "in": rects, "in_boards": out, "in_tops": names}
