"""The 6085 keyboard's circuit board: table of places and drawn pictures (art stage, no Blender).

Places are pixels of the photo of the opened keyboard (3883 wide, 7.85 to a millimetre); see xdr6085.sources.md."""

import art
import inside_art as ia

K = 8  # drawn pixels to a millimetre on the strip that shows
X0, X1, Y0, Y1, SPLIT = (
    -182.0,
    185.6,
    19.0,
    175.0,
    146.0,
)  # board in the flat keyboard frame; the strip lies behind SPLIT
AMBER, COPPER, TIN = (138, 74, 20), (206, 128, 58), (196, 192, 180)

# x, y, pins, mm between the rows, print
CHIPS = [
    (1061, 652, 16, 7.62, "am26", ["AM26LS31PC"]),
    (1298, 628, 24, 15.24, "sn154", ["SN74154N"]),
    (1645, 648, 14, 7.62, "sn03", ["SN74LS03N"]),
    (2800, 665, 14, 7.62, "h101", ["7801", "64H101"]),
    (3232, 618, 40, 15.24, "d8048", ["D8048HC 291"]),
]
# x, y, lies along x?, colours of its bands
RESISTORS = [
    (752, 560, True, "oro"), (757, 602, True, "kwo"), (1025, 573, True, "orr"), (643, 683, True, "orr"),
    (1732, 625, False, "yko"), (1754, 620, False, "ork"), (1776, 620, False, "rrk"), (1800, 625, False, "rrr"),
    (2204, 625, False, "rko"), (2230, 625, False, "kko"), (2258, 625, False, "krk"), (2492, 630, False, "yoy"), (2517, 630, False, "yoy"), (2541, 630, False, "yry"),
    (2362, 634, True, "oko"), (2362, 657, True, "oko"), (2362, 679, True, "oko"), (2362, 706, True, "oko"),
]  # fmt: skip
CANS = [(712, 680, 7.6), (1760, 688, 7.0)]
# x, y, diameter, stands along x?
DISCS = [(715, 610, 7.6, False), (1095, 572, 8.4, True), (1157, 580, 7.0, False), (1557, 650, 6.0, False), (2142, 615, 7.6, False), (2180, 625, 7.0, False), (2720, 685, 7.6, False),
         (2430, 635, 3.6, False), (2462, 635, 3.6, False), (2430, 695, 3.6, False), (2462, 695, 3.6, False)]  # fmt: skip
BLUES = [(2995, 630), (2993, 672)]
# bare wire links: x, y, length in pixels, along x?
LINKS = [(968, 646, 82, False), (1168, 668, 75, False), *((x, 650, 80, False) for x in (1435, 1459, 1507)), (1857, 625, 80, False), (2080, 645, 80, False),
         *((x, 628, 84, False) for x in (2566, 2591, 2615, 2648)), *((x, 662, 84, False) for x in (2889, 2913, 2937)),
         (762, 642, 66, True), (1540, 578, 80, True), (1855, 707, 80, True), (1975, 707, 70, True), (3146, 710, 72, True)]  # fmt: skip
JACK, SLAB, SIP = (1991, 631), (1895, 642), (3322, 712)
RIVETS = [(715, 790), (3330, 800), (722, 1505), (723, 1655), (3043, 1508), (3037, 1655)]


def mm(x, y):
    """Photo pixel -> flat keyboard frame, mm."""
    return (x - 1983) / 7.85, (1890 - y) / 7.83


def strip():
    b = ia.Board(X1 - X0, Y1 - SPLIT, AMBER, lambda x, y: ((x - X0) * K, (Y1 - y) * K), 31, COPPER, K)
    b.fabric(46, dots=0.0)  # copper of the far side shows faintly through the laminate
    b.im = art.Image.blend(b.im, art.Image.new("RGB", b.im.size, AMBER), 0.6)
    b.d = art.ImageDraw.Draw(b.im)
    dark = ia.mix(AMBER, (0, 0, 0), 0.5)

    def hole(x, y):
        b.dot(x, y, 0.8, ia.mix(AMBER, TIN, 0.55), dark)

    for x, y, pins, wide, _, _ in CHIPS:
        cx, cy = mm(x, y)
        for i in range(pins // 2):
            for s in (-1, 1):
                hole(cx + (i - (pins / 2 - 1) / 2) * 2.54, cy + s * wide / 2)
    for x, y, along, _ in RESISTORS:
        cx, cy = mm(x, y)
        for s in (-1, 1):
            hole(*((cx + s * 5, cy) if along else (cx, cy + s * 5)))
    for x, y, ln, along in LINKS:
        cx, cy = mm(x, y)
        for s in (-1, 1):
            hole(*((cx + s * ln / 15.7, cy) if along else (cx, cy + s * ln / 15.7)))
    return b.im


def below(stems):
    """Solder side, drawn from the places of the keys: no photo shows it."""
    k = 3
    b = ia.Board(X1 - X0, Y1 - Y0, (150, 92, 44), lambda x, y: ((x - X0) * k, (Y1 - y) * k), 32, (206, 140, 78), k)
    b.fabric(150, dots=0.0)
    for x, y in stems:
        for dx, dy in ((-2.5, 3.8), (2.5, 3.8)):
            b.dot(x + dx, y + dy, 1.1, TIN)
    for x, y, pins, wide, _, _ in CHIPS:
        cx, cy = mm(x, y)
        for i in range(pins // 2):
            for s in (-1, 1):
                b.dot(cx + (i - (pins / 2 - 1) / 2) * 2.54, cy + s * wide / 2, 0.8, TIN)
    return b.im


def open_art(a):
    from machines import xdr6085_kbd as kbd

    top, low = strip(), below([kbd.stem(k) for k in kbd.layout()])
    at = art.Atlas(top.width + 16, top.height + low.height + 60, bg=(*AMBER, 255), pad=5)
    rects = {"strip": at.add(top), "below": at.add(low)}
    for n, c in (("plain", AMBER), ("edge", ia.mix(AMBER, (0, 0, 0), 0.2))):
        r = at.add(art.Image.new("RGB", (18, 18), c))
        rects[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/xdr_kbd_board.png")
    pics = [
        (n, ia.top(pins / 2 * 2.54 + 0.6, 6.3 if wide < 10 else 13.9, rows, 0, "dip", 12))
        for _, _, pins, wide, n, rows in CHIPS
    ]
    extra = {
        "shell": (158, 162, 160),
        "clear": (188, 188, 172),
        "cleardark": (140, 141, 126),
        "green": (112, 186, 96),
        "ceram": (196, 104, 40),
        "bluecap": (36, 120, 186),
        "rtan": (206, 172, 122),
    }
    uv, rs = ia.pack(pics, f"{a}/xdr_kbd_bits.png", (1024, 768), extra)
    return {"kb_board": rects, "kb_uv": uv, "kb_rects": rs}
