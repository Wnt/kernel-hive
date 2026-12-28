"""Artwork for the inside of the Atari TT030: both sides of the main board, the two memory boards, the board of the hard disk,
and an atlas with chip faces, labels and bands. All drawn from tt030_layout.py; no photo is used."""

import math
import random

import art
from machines import atarist_inart as st
from machines import tt030_layout as lay
from machines.zx81_art import face

W, H = lay.X1 - lay.X0, lay.DEEP
K = 2048 / W
SILK, PAD, PAD_HI = st.SILK, st.PAD, st.PAD_HI
MASK, TRACK, OPEN = (14, 46, 40), (24, 70, 56), (30, 96, 42)
COLOURS = {
    **st.COLOURS, "ceramic": (214, 152, 40), "sip": (30, 30, 32), "rpack": (190, 28, 44), "chip": (44, 44, 47), "capgrey": (128, 128, 136), "filter": (58, 108, 178), "green": (30, 168, 136),
    "din96": (226, 223, 208), "hole": (120, 100, 58), "steelcan": (176, 170, 158), "pcbedge": (40, 84, 52), "sheet": (156, 170, 178), "sockbrown": (70, 44, 36), "dipblue": (28, 104, 190), "coat": (142, 74, 68),
    "quad": (62, 62, 66), "ribbon": (190, 190, 192), "fibre": (120, 104, 94), "wireyellow": (222, 178, 40), "wireblack": (30, 30, 32), "wireorange": (222, 104, 60), "wirewhite": (222, 220, 212), "kapton": (180, 96, 32), "brown": (92, 62, 48),
}  # fmt: skip
READ = {
    "U100": "U100",
    "U210": "U210",
    "fpu": "U408",
    "scc": "U902",
}  # the only places whose number can be read on the photos
QUIET = [
    (-182, -121, 1, 25),
    (62, 100, 62, 82),
    (-209, -165, 199, 248),
    (-165, -122, 214, 248),
    (206, 220, 82, 118),
    (196, 220, 200, 248),
    (86, 104, 210, 248),
    (120, 178, 20, 28),
    (-66, -48, 18, 50),
]


class Page(st.Sheet):
    """A sheet whose lower left x and upper y are not zero."""

    def __init__(self, x0, d0, w, h, k, bg):
        super().__init__(w, h, k, bg)
        self.o = (x0, d0)

    def at(self, x, d):
        return ((x - self.o[0]) * self.k, (d - self.o[1]) * self.k)

    def path(self, pts, w, col):
        self.d.line([self.at(*p) for p in pts], fill=col, width=max(1, round(w * self.k)), joint="curve")

    def disc(self, x, d, r, col):
        a, b = self.at(x, d)
        self.d.ellipse((a - r * self.k, b - r * self.k, a + r * self.k, b + r * self.k), fill=col)

    def rect(self, x0, d0, x1, d1, fill=None, line=None, w=0.35):
        self.d.rectangle((*self.at(x0, d0), *self.at(x1, d1)), fill=fill, outline=line, width=max(1, round(w * self.k)))

    def text(self, x, d, s, size, col=SILK, turn=0):
        self.word(x - self.o[0], d - self.o[1], s, size, col, turn)


def tracks(p, seed, col, n, box, busy):
    """Bundles of parallel tracks with 45 degree bends, laid between the parts."""
    rnd = random.Random(seed)
    x0, x1, d0, d1 = box
    for _ in range(n):
        x, d, many = rnd.uniform(x0 + 6, x1 - 30), rnd.uniform(d0 + 6, d1 - 6), rnd.randint(3, 12)
        a, b, c = rnd.uniform(10, 60), rnd.uniform(6, 34) * rnd.choice((-1, 1)), rnd.uniform(8, 46)
        turn = rnd.random() < 0.5
        for i in range(many):
            q = i * 0.62
            pts = [
                (0, q),
                (a - q * math.copysign(0.41, b), q),
                (a + abs(b) - q * math.copysign(0.41, b), b + q),
                (a + abs(b) + c, b + q),
            ]
            pts = [(x + (v if turn else u), d + (u if turn else v)) for u, v in pts]
            pts = [(min(max(u, x0 + 2), x1 - 2), min(max(v, d0 + 2), d1 - 2)) for u, v in pts]
            p.path(pts, 0.22, col)
    for _ in range(n * 3):
        x, d = rnd.uniform(x0 + 4, x1 - 4), rnd.uniform(d0 + 4, d1 - 4)
        if all(abs(x - a) > 1.7 or abs(d - b) > 1.7 for a, b in busy):
            p.disc(x, d, 0.45, PAD)
            p.disc(x, d, 0.17, (52, 66, 58))


def pads(p, pts, r=0.85):
    for x, d in pts:
        p.disc(x, d, r, PAD)
        p.disc(x - 0.1, d - 0.1, r * 0.6, PAD_HI)


def outline(p, x, d, w, h):
    p.rect(x - w / 2, d - h / 2, x + w / 2, d + h / 2, None, SILK)


def main_board(path, under):
    p = Page(lay.X0, 0, W, H, K, (18, 66, 44) if under else MASK)
    holes = lay.through_pads()
    for x0, x1, d0, d1 in QUIET if not under else ():  # ground areas under bare green mask
        p.rect(x0 * S, d0 * S, x1 * S, d1 * S, OPEN)
    p.poly(
        [
            (q[0] * S - lay.X0, q[1] * S)
            for q in ((80, 199), (97, 199), (97, 213), (104, 220), (104, 249), (90, 249), (90, 226), (80, 222))
        ],
        OPEN,
    )
    tracks(p, 30 + under, (30, 96, 62) if under else TRACK, 260, (lay.X0, lay.X1, 27, 230), holes)
    for x0, x1, d0, d1 in (
        (lay.X0, lay.X1, H - 3, H),
        (lay.X0, lay.X0 + 3.6, 208, H),
        (lay.X1 - 3.4, lay.X1, 62, H),
        (lay.X0, -126, 0, 1.6),
    ):
        p.rect(x0, d0, x1, d1, (160, 164, 158))
    if not under:
        silk(p)
        for _, x, d, n, pitch, body, *_ in lay.SQUARES:
            for u, v in lay.quad_pads(x, d, n, pitch, body):
                p.disc(u, v, min(0.55, pitch * 0.42), PAD_HI)
        for x, d in lay.SMALL:
            for u, v in lay.dip_pads(x, d, 20, 10.4):
                p.disc(x + (u - x) / 2, v, 0.5, PAD_HI)
    pads(p, holes)
    for x, d, r, ring in lay.HOLES:
        p.disc(x, d, ring, (176, 180, 174))
        p.disc(x, d, ring * 0.84, (150, 154, 148))
        p.disc(x, d, r + 0.1, (14, 16, 15))
    p.save(path, 0.4 if under else 0.5)


def silk(p):
    for ref, x, d, pins, wide, *_ in (*lay.CHIPS, *lay.RAM):
        w, h = pins / 2 * 2.54 + 1.4, wide + 2.6
        outline(p, x, d, w, h)
        if ref in READ:
            p.text(x + w / 2 - 3, d + h / 2 + 1.1, ref, 1.3)
    for ref, x, d, _, _, body, sock, *_ in lay.SQUARES:
        q = body + (9.4 if sock else 4.4)
        outline(p, x, d, q, q)
        if ref in READ:
            p.text(x - q / 2 - 1.2, d, READ[ref], 1.3, turn=90)
    for x, d, along, _, ln, _, _ in lay.AXIAL:
        w, h = (3.4, ln + 3.2) if along else (ln + 3.2, 3.4)
        outline(p, x, d, w, h)
    for x, d, ln, _ in lay.PACKS:
        outline(p, x, d, ln + 1.6, 2.8)
    for x, d in lay.WHITE:
        outline(p, x, d, 22, 9.6)
    for x, d, _, _, name in lay.METAL:
        outline(p, x, d, 22, 14)
    for d in (236, 250.6):  # two empty places by the switches
        outline(p, 213, d, 21.5, 6)
        outline(p, 213, d, 24, 11)
        pads(p, lay.dip_pads(213, d, 18, 7.62))
    x, d, n = lay.POWER
    outline(p, x, d, 11.4, n * 3.96 + 12)
    p.text(x, d + 32, "J100", 1.5)
    for x, d, ln in lay.FRONT_PLUGS:
        outline(p, x, d, ln, 9)
    for x, d, c, r in lay.HEADERS:
        outline(p, x, d, c * 2.54 + 2.4, r * 2.54 + 2.4)
    for t, x, d in (
        ("EO", -139, 175),
        ("OE", -92, 175),
        ("OO", -139, 215.4),
        ("EE", -92, 215.4),
        ("RP100", 57, 138.6),
        ("RP101", 80, 139.6),
        ("J802", 200, 206),
        ("Q402", 203, 78),
    ):
        p.text(x * S, d * S, t, 1.5)
    p.text(152, 257.5, "COPYRIGHT  ATARI  CORPORATION  1991   CA400770-     REV", 1.8)
    p.rect(-203, 243, -158, 252, (206, 206, 200))  # white sticker with the assembly number
    p.text(-180.5, 247.5, "CA401146-001 REV.H", 1.9, (120, 120, 120))


# --- memory boards and the disk's board: all on one sheet -----------------------------------------

S = lay.S
ST = (97.0 * S, 61.0 * S, 106.0 * S, 149.0 * S)  # x, d of the rear left corner, width, length
TT = (-183.0 * S, 151.0 * S, 170.0 * S, 80.0 * S)
ST_CHIPS = lay.sc(
    [(106.0 + 12.4 * i, d) for d in (86.7, 110.5) for i in range(8)]
)  # small outline memories, standing along the depth
ST_DIPS = lay.sc([(f"D{i}", 115 + 34.0 * i, 142, 20, 7.62, 0, ("SN74ALS244AN",)) for i in range(3)], 1)
ST_WHITE = lay.sc([(112, 129.6), (145, 129.6), (178, 129.6)])
ST_MCU = (147 * S, 174.5 * S)
TT_CHIP, TT_WHITE, TT_BARS = (
    (-42.0 * S, 193.0 * S),
    lay.sc([(-64, 221), (-41, 221)]),
    [(178 + 11.2 * i) * S for i in range(4)],
)
HD = (0.0, 0.0, 98.0, 126.0)
HD_CHIPS = [
    (20, 38, 15, 15),
    (60, 12, 15, 13),
    (68, 28, 13, 6),
    (52, 54, 15, 13),
    (37, 49, 11, 6),
    (34, 61, 16, 7),
    (18, 59, 8, 10),
    (30, 76, 14, 14),
    (15, 82, 7, 12),
    (28, 96, 14, 11),
    (49, 96, 13, 13),
    (68, 80, 13, 24),
    (34, 22, 8, 10),
    (80, 30, 8, 10),
]
SHEET = (396.0, 160.0)  # mm of the common sheet; where each board lies on it
AT = {"st": (2, 2), "tt": (115, 2), "hdd": (296, 2)}


def cards(path):
    k = 2048 / SHEET[0]
    full = art.Image.new("RGB", (2048 * 2, round(SHEET[1] * k) * 2), (24, 70, 42))
    st_ = Page(*ST, k, (16, 58, 40))
    x, d, w, h = ST
    busy = [p for c in ST_DIPS for p in lay.dip_pads(*c[1:5])]
    busy += [p for q in ST_WHITE for p in lay.dip_pads(*q, 16, 7.62)]
    tracks(st_, 7, (28, 86, 56), 60, (x, x + w, d, d + h), busy)
    for cx, y in (lay.DIN96["st_rear"], lay.DIN96["st_front"]):
        for i in range(32):
            for j in range(3):
                u, v = cx + (i - 15.5) * 2.54, y + (j - 1) * 2.54
                st_.disc(u, v, 0.95, (196, 184, 132))
                st_.disc(u, v, 0.4, (60, 66, 50))
        outline(st_, cx, y, 84, 9)
    pads(st_, busy, 0.75)
    for c in ST_CHIPS:
        outline(st_, *c, 9.8, 18.6)
        for i in range(10):
            for s in (-1, 1):
                st_.disc(c[0] + s * 3.9, c[1] + (i - 4.5) * 1.27, 0.45, PAD_HI)
        outline(st_, c[0], c[1] + 11.2, 7.4, 3)
    for c in ST_DIPS:
        outline(st_, c[1], c[2], 27, 10.2)
    for q in ST_WHITE:
        outline(st_, *q, 22, 9.6)
    outline(st_, *ST_MCU, 38, 38)
    st_.text(107, 170, "COPYRIGHT ATARI CORPORATION", 1.5, turn=90)
    tt = Page(*TT, k, (16, 72, 46))
    x, d, w, h = TT
    tracks(tt, 11, (30, 104, 66), 46, (x, x + w, d + 10, d + h), [])
    for i in range(32):
        for j in range(3):
            tt.disc(
                lay.DIN96["tt_ram"][0] + (i - 15.5) * 2.54,
                lay.DIN96["tt_ram"][1] + (j - 1) * 2.54,
                0.95,
                (196, 184, 132),
            )
    for q in TT_BARS:
        pads(tt, [(-139 + (i - 14.5) * 2.54, q) for i in range(30)], 0.75)
        tt.rect(-184, q - 1.8, -96, q + 1.8, None, SILK)
    for q in TT_WHITE:
        pads(tt, lay.dip_pads(*q, 16, 7.62), 0.75)
        outline(tt, *q, 22, 9.6)
    outline(tt, *TT_CHIP, 40, 40)
    tt.text(-84, 235, "RP102", 1.5)
    hd = Page(*HD, k, (20, 98, 72))
    tracks(hd, 5, (34, 124, 92), 60, (0, 98, 0, 126), [])
    for a, b, u, v in HD_CHIPS:
        for i in range(int(u / 1.6)):
            for s in (-1, 1):
                hd.disc(a - u / 2 + 0.8 + i * 1.6, b + s * (v / 2 + 0.5), 0.45, PAD_HI)
    rnd = random.Random(3)
    for _ in range(150):  # tiny surface parts
        a, b = rnd.uniform(5, 92), rnd.uniform(5, 108)
        if all(abs(a - q[0]) > q[2] / 2 + 2 or abs(b - q[1]) > q[3] / 2 + 2 for q in HD_CHIPS):
            hd.rect(
                a,
                b,
                a + 1.8,
                b + 0.9,
                rnd.choice(((40, 40, 42), (170, 150, 120), (206, 206, 200))),
                (196, 200, 196),
                0.2,
            )
    pads(hd, [(49 + (i - 24.5) * 1.78, 115 + 2.5 * j) for i in range(50) for j in (0, 1)], 0.6)
    for s, at in ((st_, AT["st"]), (tt, AT["tt"]), (hd, AT["hdd"])):
        full.paste(s.im, (round(at[0] * k * 2), round(at[1] * k * 2)))
    full.resize((2048, full.height // 2), art.Image.LANCZOS).save(path)


def card_uv(name, x, d):
    """Place on the sheet of a point of a board: st, tt in the case frame's x and d; hdd in its own mm."""
    x0, d0 = {"st": ST, "tt": TT, "hdd": HD}[name][:2]
    a, b = AT[name]
    return (x - x0 + a) / SHEET[0], 1 - (d - d0 + b) / SHEET[1]


def quad_face(lines, side, bg=None):
    k = 9
    im = art.Image.new("RGB", (round(side * k),) * 2, bg or COLOURS["quad"])
    d = art.ImageDraw.Draw(im)
    d.ellipse((side * k / 2 - 6, 9, side * k / 2 + 6, 21), fill=(34, 34, 36))
    size = side * 0.088
    size *= min(1, side * k * 0.86 / max(face("cond", size * k / 0.72).getlength(t) for t in lines))
    for i, t in enumerate(lines):
        d.text(
            (side * k / 2, side * k * 0.52 + (i - (len(lines) - 1) / 2) * size * 1.65 * k),
            t,
            font=face("cond", size * k / 0.72),
            fill=(176, 176, 172),
            anchor="mm",
        )
    return im


def tos_label(word):
    """Window sticker of a TOS chip as far as it reads on the photo; the rest of the chip is bare ceramic."""
    im = art.Image.new("RGB", (410, 130), (62, 52, 52))
    d = art.ImageDraw.Draw(im)
    d.rectangle((60, 14, 316, 116), fill=(222, 222, 216))
    for y, t, s in ((36, "©1993  ATARI", 26), (66, "TT-TOS 3.06", 26), (96, word, 26)):
        d.text((188, y), t, font=face("cond", s), fill=(34, 34, 36), anchor="mm")
    return im.rotate(-90, expand=True)


def psu_label():
    """Phihong's label, read from the photo; no serial number."""
    k = 8
    im = art.Image.new("RGB", (82 * k, 60 * k), (222, 222, 216))
    d = art.ImageDraw.Draw(im)
    ink = (36, 36, 38)
    d.rectangle((8, 8, 82 * k - 8, 60 * k - 8), outline=ink, width=3)
    for y in (13, 27, 45):
        d.line((8, y * k, 82 * k - 8, y * k), fill=ink, width=2)
    d.line((38 * k, 13 * k, 38 * k, 27 * k), fill=ink, width=2)
    d.rectangle((3 * k, 3.4 * k, 9 * k, 10.4 * k), fill=ink)
    for x, y, s, t in (
        (26, 7, 4.4, "PHIHONG"),
        (20, 17, 2.4, "MODEL: PSM-5341"),
        (20, 22.6, 1.6, "INPUT: 100-240V ~ 50-60Hz"),
        (60, 16.4, 1.7, "OUTPUT   +5V   +12V"),
        (60, 20.6, 1.7, "-12V"),
        (41, 31, 2.2, "WARNING: NO USER SERVICEABLE PARTS INSIDE"),
        (41, 37, 1.6, "TO BE SERVICED BY QUALIFIED PERSONNEL ONLY"),
        (41, 41.4, 1.6, "DISCONNECT THE MAINS BEFORE OPENING"),
        (20, 52, 1.8, "MADE IN TAIWAN"),
    ):
        d.text((x * k, y * k), t, font=face("cond", s * k / 0.72), fill=ink, anchor="mm")
    return im


def artwork(a):
    main_board(f"{a}/tt030_board.png", 0)
    main_board(f"{a}/tt030_under.png", 1)
    cards(f"{a}/tt030_cards.png")
    at = art.Atlas(2048, 2560, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {}
    for ref, _, _, pins, wide, _, lines in (*lay.CHIPS, *lay.RAM[:1], *ST_DIPS[:1]):
        if ref in lay.ROMS:
            pics["ic_" + ref] = tos_label(lines[0])
        elif lines:
            pics["ic_" + ref] = st.chip_face(
                wide - 2.0, pins / 2 * 2.54 + 0.3, lines, 2.0 if wide > 10 else 1.5, bg=COLOURS["chip"]
            )
    for ref, _, _, _, _, body, _, lines, _ in lay.SQUARES:
        if lines and (not ref.startswith("funnel") or ref == "funnel1"):
            pics["sq_" + ref] = quad_face(lines, body, (58, 50, 50) if ref == "cpu" else None)
    pics["sq_stmcu"] = quad_face(("9031TGB", "C301220-001A", "(C) ATARI 1990"), 27.6)
    pics["sq_ttmcu"] = quad_face(("9025FJB", "C300869-001A", "(C) ATARI 1990", "-31 I60605-01"), 29.3)
    for b in sorted({q[3][4:] for q in lay.AXIAL if q[3].startswith("res_")}):
        pics["res_" + b] = st.strip(
            (120, 164, 206) if b == "ubu" else (150, 190, 120) if b == "gub" else COLOURS["resistor"],
            {"noo": "rrk", "ubu": "urk", "gub": "gkr"}.get(b, b),
        )
    for n, ink in (("bluecan", (222, 230, 238)), ("navy", (150, 156, 190)), ("capgrey", (70, 70, 74))):
        pics["can_" + n] = st.sleeve(COLOURS[n], ink, "")
    for _, _, w, h, name in lay.METAL:
        pics["y_" + name] = st.plate(
            w,
            h,
            COLOURS["steelcan"],
            (70, 64, 58),
            [
                (w / 2, h * 0.36, 1.7, name),
                (w / 2, h * 0.68, 1.4, "SCT 9120" if name != "32.215905" else "C398068-001"),
            ],
            12,
        )
    pics["white"] = st.plate(
        20, 6.6, (226, 226, 220), (60, 60, 62), [(12, 3.3, 1.9, "898-3-R47"), (3.4, 3.3, 1.7, "BI")], 12
    )
    pics["psu"] = psu_label()
    pics["battery"] = st.plate(
        50,
        13,
        (222, 220, 208),
        (40, 40, 42),
        [
            (14, 3, 2.2, "TADIRAN"),
            (14, 7, 1.7, "TL-5242/W  3.6 V"),
            (34, 3, 1.5, "WARNING: Fire, Explosion"),
            (34, 6, 1.5, "and Severe Burn Hazard."),
            (34, 9, 1.5, "Do Not Recharge."),
        ],
        9,
    )
    pics["dip8"] = st.plate(
        21,
        9.4,
        COLOURS["dipblue"],
        (230, 232, 236),
        [(3, 1.5, 1.4, "ON"), *((1.8 + 2.5 * i, 8.1, 1.2, str(i + 1)) for i in range(8))],
        12,
    )
    ribbon = art.Image.new("RGB", (640, 24), COLOURS["ribbon"])
    for i in range(64):
        art.ImageDraw.Draw(ribbon).line((i * 10, 0, i * 10, 24), fill=(160, 160, 163), width=2)
    pics["ribbon"] = ribbon
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/tt030_inside.png")
    return {"in_uv": uv, "in": rects}
