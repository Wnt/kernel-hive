"""The boards of the SGI Fuel drawn from the tables in `fuel_layout`."""

from machines.indy import board_art as ib
from machines.indy.board_art import LEG, mix, Painter, SILK
from machines.fuel import layout as lay
from machines.o2.board_art import Board

GREEN, PIMM = (30, 78, 46), (44, 96, 48)
PURPLE, CAN = (108, 88, 176), (198, 200, 202)

ib.POINTS.update(lay.points())
for _n, _c in (("fuel_main", GREEN), ("fuel_pimm", PIMM), ("fuel_gfx", (26, 82, 58))):
    ib.MASK[_n], ib.RIM[_n] = _c, mix(_c, (180, 190, 90), 0.4)
for _n, _c in {"relayyellow": (226, 188, 48), "amber": (206, 142, 66), "pale": (214, 216, 212), "chip": ib.CHIP, "header": (28, 28, 30), "tin": (186, 180, 160)}.items():  # fmt: skip
    ib.PLAIN.setdefault(_n, _c)


def can(p, x, y, r, polymer):
    """Aluminium capacitor from above on its black foot; the polymer ones wear a purple half."""
    p.rect(x, y, 2 * r + 0.6, 2 * r + 0.6, (32, 32, 34), 0.4)
    for s in (-1, 1):
        p.rect(x, y + s * (r + 0.9), 1.4, 1.6, LEG, 0, 190)
    p.disc(x, y, r, CAN, 200)
    k = p.k
    q = ((x - r * 0.94) * k, (y - r * 0.94) * k, (x + r * 0.94) * k, (y + r * 0.94) * k)
    p.d.chord(q, 100, 220 if polymer else 200, fill=PURPLE if polymer else (40, 40, 44))
    for i, s in enumerate(("E2N", "220", "16V")):
        p.text(x + r * 0.2, y + (i - 1) * r * 0.55, s, r * 0.42, 0, (110, 100, 140) if polymer else (60, 60, 64), False)


def letters(p, xs, ys):
    """The board is divided into fields named A, B, C …, white lines between them."""
    for i, x in enumerate(xs):
        p.line([(x, ys[0]), (x, ys[1])], SILK, 0.25)
        p.text(x + 4, ys[1] - 3, "ABCDEFGHJ"[i], 2.6)


def main_board():
    p = Board(lay.MAIN, "fuel_main", 5.6, "fuel_main", 51)
    p.ground()
    at = lay.page
    letters(p, (14, 52, 92, 134, 176, 216), (3, 46))
    letters(p, (30, 70, 110, 150), (246, 262))
    for y in lay.DIMMS:
        p.shadow(*at(279, y), 202, 12, 0.7)
    for y in lay.PCI:
        p.shadow(*at(237.5, y), 134, 10, 0.6)
    for x, y, w, h, *_ in lay.SINKS:
        p.shadow(*at(x, y), w + 3, h + 3, 0.6)
    for y in (125, 126.6):  # two rows of points above the memory
        for i in range(120):
            p.via(*at(206 + i * 1.2, y), 0.4)
    p.smalls()
    for q in lay.PARTS:
        p.chip(q)
    for x, y in lay.CHOKES:
        p.rect(*at(x, y), 14, 14, (32, 32, 34), 0.8)
        p.rect(*at(x, y), 12.4, 12.4, (62, 62, 66), 0.6, 60)
        p.text(*at(x, y - 1), "1R0", 2.4, 180, (150, 150, 152), False)
        p.text(*at(x, y + 1.6), "0243", 2.4, 180, (150, 150, 152), False)
    for x, y, r in lay.CAPS:
        can(p, *at(x, y), r, r in (4, 3))
    x, y = at(*lay.SILK_BOX[:2])
    p.outline(x, y, *lay.SILK_BOX[2:], 0, SILK, 0.4)
    for x, y in ((371.5, 176), (371.5, 163)):  # edge pads beside the power socket
        for s in (-1, 1):
            for i in range(8):
                p.rect(at(x, 0)[0] + s * 3, at(0, y)[1] + (i - 3.5) * 1.2, 2.6, 0.7, (214, 166, 72), 0, 220)
    for q in lay.BOLTS:
        p.ring(*at(*q), 4.6, 1.8)
    a, b = at(325, 283)
    p.d.polygon(
        [((a + u) * p.k, (b + v) * p.k) for u, v in ((-4, 1.6), (0, -2.4), (2, -0.6), (-2, 3.4))], fill=(226, 206, 60)
    )
    x, y = at(171, 345)
    p.rect(40, 256, 26, 4.4, (232, 156, 40), 0.6)
    p.text(40, 256, "MWG334", 2.2, 0, (40, 30, 20))
    p.text(150, 38, "SILICON GRAPHICS, INC.", 2.0)
    p.text(150, 42, "ASSY NO. 030-1707-", 1.8, bold=False)
    for i, (x, y) in enumerate(((205, 131), (205, 143), (205, 154), (205, 166))):
        p.text(*at(x + 4, y - 1.6), f"DIMM {i}", 1.6)
    r = p.rng
    for _ in range(90):
        q = (
            r.uniform(8, 240),
            r.choice((r.uniform(8, 44), r.uniform(100, 112), r.uniform(190, 218), r.uniform(288, 304))),
        )
        p.text(*q, f"{r.choice('ABCDEFGHJKLM')}{r.randint(1, 9)}{r.choice('ABCDEFGH')}{r.randint(1, 9)}", 1.1, r.choice((0, 0, 90)), bold=False)  # fmt: skip
    return p.done()


def processor_board():
    p = Board(lay.PIMM, "fuel_pimm", 6.0, "fuel_pimm", 52)
    p.ground()

    def at(x, y):
        return lay.page(x, y, lay.PIMM_ORG)

    x, y, w, h, *_ = lay.PIMM_SINK
    p.shadow(*at(x, y), w + 3, h + 3, 0.6)
    letters(p, (3, 38, 76, 112), (136, 166))
    p.line([(2, 136), (150, 136)], SILK, 0.25)
    r = p.rng
    for _ in range(120):  # short gold dashes all over the free ground
        x, y = r.uniform(4, 150), r.uniform(138, 166)
        p.rect(x, y, 3.4, 0.7, (150, 160, 72), 0.2, 80)
    p.smalls()
    for q in lay.PIMM_PARTS:
        p.chip(q)
    for x, y, c in lay.PIMM_CAPS:
        can(p, *at(x, y), c, x != 450)
    p.rect(118, 141, 34, 5, (230, 232, 230), 1)
    p.text(118, 141, "030-2023-001 REV.B", 2.4, 0, (50, 52, 54))
    p.rect(122, 152, 24, 7, (236, 168, 40), 0.8)
    for i in range(26):
        p.rect(113 + i * 0.72, 150.6, r.choice((0.25, 0.4)), 2.8, (40, 30, 20))
    p.text(122, 154, "MWX852", 2.0, 0, (40, 30, 20))
    p.text(78, 26, "sgi", 9, 0, mix(PIMM, SILK, 0.7), False)
    for q in lay.PIMM_BOLTS:
        p.ring(*at(*q), 4.2, 1.8)
    return p.done()


def graphics_board():
    """VPro board under its heat spreader: only the two ends and the edge that plugs in stay in sight."""
    p = Board(lay.GFX, "fuel_gfx", 3.4, "fuel_gfx", 53)
    p.ground()
    for a, b in ((74, 105), (120, 214)):
        p.fingers(a, b, 2.8, 5.4, 1.27)
    p.smalls()
    for x in (20, 262, 284):
        for y in (36, 66, 96, 126):
            p.chip((x, y, 12, 20, 1.6, "ssop:v", 0, ("?",)))
    p.text(256, 160, "SiliconGraphics", 4)
    p.text(256, 165, "030-1826-", 2.4)
    p.rect(200, 163, 26, 5, (232, 156, 40), 0.6)
    p.text(200, 163, "LXR217", 2.2, 0, (40, 30, 20))
    for q in ((6, 14), (294, 14), (6, 166), (294, 166), (150, 166)):
        p.ring(*q, 4, 1.8)
    return p.done()


def dimm():
    class Size:
        size = lay.DIMM

    p = Painter(Size, "fuel_main", 5.5, None, 54)
    p.ground()
    w, h = lay.DIMM
    p.fingers = Board.fingers.__get__(p)
    for a, b in ((4, 46), (50, 120), (124, 172)):
        p.fingers(a, b, h - 1.8, 3.2, 1.27)
    for i in range(9):
        x = 14 + i * 18.5
        for y in (9.4, 24):
            p.legs(x, y, 13, 9, "v", 0.8, 1.3, 0.36)
            p.rect(x, y, 13, 9, ib.CHIP, 0.2)
            for v in (-1.6, 0.8):
                for j in range(8):
                    p.rect(x + (j - 3.5) * 1.3, y + v, p.rng.uniform(0.5, 1.0), 0.9, (108, 110, 108))
        for y in (17, 32.6):
            p.rect(x + 8, y, 1.0, 1.8, LEG, 0, 160)
    return p.done()
