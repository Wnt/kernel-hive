"""Printed matter inside the Power Mac G5 dual 2.5 GHz on one sheet: that of the sibling, with its own card, radiator, labels and
memory. Redrawn from photos. No serial numbers; bars are random."""

import art
from machines.indy import board_art as ib
from machines.indy.board_art import mix
from machines.indy.inside_art import galvanised
from machines.fuel import inside_art as fi
from machines.g5 import board_art as bb, guide_art as g5_guide_art, inside_art as old
from machines.g5hd import card as gc
from machines.lisa import inside_art as li
from machines.next import inside_art as ni
from machines.o2 import inside_art as o2
from machines.fuel.layout import scatter
from machines.o2.board_art import Board

SIZE = old.SIZE
BLUE = (28, 62, 128)
COLOURS = old.COLOURS | {"shroud": ((198, 200, 203), 70), "coppery": ((206, 134, 90), 150), "cardblue": (BLUE, 0), "goldtab": ((206, 164, 62), 190), "capblue": ((58, 124, 196), 0), "capcyan": ((86, 192, 204), 0), "purple": ((122, 74, 168), 0)}  # fmt: skip

ib.POINTS["g5hd_card"] = scatter(gc.CARD.size, gc.busy(), 520, 900, 31)
ib.POINTS["g5hd_back"] = scatter(gc.CARD.size, [(75, 48, 30, 30), (200, 50, 60, 60), (70, 48, 60, 60)], 620, 1100, 32)
for _n in ("g5hd_card", "g5hd_back"):
    ib.MASK[_n], ib.RIM[_n] = BLUE, mix(BLUE, (170, 190, 220), 0.4)


def card(back=False):
    name = "g5hd_back" if back else "g5hd_card"
    p = Board(gc.CARD, name, 2.0 if back else 4.6, name, 72)
    p.ground()
    p.smalls()
    for a, b in gc.TABS:
        p.fingers(a + 0.6, b - 0.4, 102.4, 6.6, 1.0)
    for x, y in gc.HOLES:
        p.ring(*gc.on(x, y), 2.7, 1.5)
    if back:
        bb._points(p, 222, 46, 26, p.rng)
        for x, y in ((190, 14), (252, 14), (190, 78), (252, 78)):
            p.ring(x, y, 3.4, 1.6)
        p.rect(60, 86, 30, 9, (234, 234, 232), 0.5)
        return p.done()
    for q in gc.PARTS:
        p.chip(q)
    for x, y, w, h in gc.LABELS:
        x, y = gc.on(x, y)
        p.rect(x, y, w, h, (234, 234, 232), 0.5)
        for i in range(int(w / 0.7) - 3):
            p.rect(x - w / 2 + 1.4 + i * 0.7, y - 1, p.rng.choice((0.2, 0.4)), min(2.6, h / 2), (36, 36, 38))
    p.text(*gc.on(925, 652), "FC", 4.4, bold=False)
    p.text(*gc.on(1062, 652), "CE", 3.6, bold=False)
    p.text(*gc.on(1225, 680), "NVIDIA", 2.4, bold=False)
    p.outline(*gc.on(855, 635), 11, 8, 0)
    p.outline(*gc.on(720, 690), 28, 4, 0)
    for _ in range(120):
        u, v = p.rng.uniform(155, 285), p.rng.uniform(4, 94)
        p.text(u, v, f"{p.rng.choice('CCRRQL')}{p.rng.randint(1, 990)}", 0.9, p.rng.choice((0, 90)), bold=False)
    return p.done()


def dimm():
    """The sibling's module with the label of the 1 GB size."""
    im, gl = bb.dimm()
    k = im.width / 133.4
    d = art.ImageDraw.Draw(im)
    d.rectangle((82 * k, 9.2 * k, 114 * k, 12.6 * k), fill=(232, 232, 230))
    d.text((98 * k, 10.8 * k), "PC3200U-30331  1GB", font=li._font(round(2 * k), False), fill=(40, 40, 42), anchor="mm")
    return im, gl


def radiator():
    """Face of the radiator, 140 x 126 mm: flat tubes with wavy fins between them."""
    k = 3
    w, h = 140 * k, 126 * k
    im, gl = art.Image.new("RGB", (w, h), (52, 53, 55)), art.Image.new("L", (w, h), 40)
    d, g = art.ImageDraw.Draw(im), art.ImageDraw.Draw(gl)
    n = 17
    step = h / n
    for i in range(n):
        y0, y1 = i * step + 0.9 * k, (i + 1) * step - 0.9 * k
        pts = []
        for j in range(int(w / 6) + 2):
            pts.append((j * 6 - 3, y0 if j % 2 else y1))
        d.line(pts, fill=(196, 198, 200), width=2)
        g.line(pts, fill=170, width=2)
        for y in (i * step, (i + 1) * step - 1):
            d.rectangle((0, y - 0.9 * k, w, y + 0.9 * k), fill=(176, 178, 180))
            g.rectangle((0, y - 0.9 * k, w, y + 0.9 * k), fill=180)
    return im, gl


def lcs():
    """Warning label over the radiator, 136 x 24 mm."""
    k = 7
    im, d = fi._blank(136, 24, k, (222, 222, 220))
    d.rectangle((0, 0, 52 * k, 24 * k), fill=(226, 206, 58))
    f = art.font("Lato:heavy", 3.5 * k)
    d.text((26 * k, 6.6 * k), "WARNING  ATTENTION", font=f, fill=(40, 38, 30), anchor="mm")
    for i in range(3):
        x = (9.5 + 12 * i) * k
        tri = [(x - 4.4 * k, 19.4 * k), (x + 4.4 * k, 19.4 * k), (x, 11.8 * k)]
        d.polygon(tri, fill=(40, 38, 30) if i == 1 else None, outline=(40, 38, 30), width=round(0.5 * k))
        ink = (226, 206, 58) if i == 1 else (40, 38, 30)
        if i == 0:
            d.line((x, 14.4 * k, x, 17 * k), fill=ink, width=round(0.7 * k))
            d.ellipse((x - 0.4 * k, 17.7 * k, x + 0.4 * k, 18.5 * k), fill=ink)
        elif i == 1:
            d.line([(x + 0.8 * k, 13.8 * k), (x - 0.8 * k, 16.4 * k), (x + 0.8 * k, 16.2 * k), (x - 0.4 * k, 18.8 * k)], fill=ink, width=round(0.7 * k))
        else:
            for e in (-1.4, 0, 1.4):
                d.line([(x + e * k, 18.6 * k), (x + (e + 0.5) * k, 17.4 * k), (x + (e - 0.3) * k, 16.4 * k), (x + e * k, 15.4 * k)], fill=ink, width=round(0.35 * k))  # fmt: skip
    for s in (-1, 1):
        d.line(((45 - 2.6) * k, (15.6 - 2.6 * s) * k, (45 + 2.6) * k, (15.6 + 2.6 * s) * k), fill=(40, 38, 30), width=round(1.3 * k))
    rows = (
        "No user serviceable parts. Opening may release hot liquid.",
        "Burn, electric shock and eye injury hazard.",
        "See the product manual or an authorized service provider.",
        "Aucune pièce réparable par l'utilisateur.",
        "Risques de brûlures et de chocs électriques.",
        "Consultez le manuel du produit.",
    )
    for i, s in enumerate(rows):
        d.text((55 * k, (3.4 + i * 2.6 + (1.0 if i > 2 else 0)) * k), s, font=li._font(round(2.1 * k), False), fill=(70, 70, 72), anchor="lm")  # fmt: skip
    return im


def hub():
    """Middle of the blower, 14.8 mm: a green eye and two words."""
    k = 12
    im = art.Image.new("RGB", (round(14.8 * k),) * 2, old.COLOURS["black"][0])
    d = art.ImageDraw.Draw(im)
    d.rectangle((6.4 * k, 1.6 * k, 10.4 * k, 5.4 * k), fill=(150, 196, 40))
    d.ellipse((4 * k, 2 * k, 9 * k, 5 * k), outline=(214, 222, 200), width=round(0.4 * k))
    for i, (s, mm) in enumerate((("NVIDIA", 2.3), ("GEFORCE 6800", 1.5), ("ULTRA", 1.5))):
        d.text((7.4 * k, (7.6 + i * 2.2) * k), s, font=li._font(round(mm * k)), fill=(222, 224, 226), anchor="mm")
    return im


def cap():
    """Cover from the open side, 182 x 178.4 mm: brushed, "G5" polished on each half, a groove between them."""
    k = 4.6
    base, _ = old.cap()
    w, h = round(182 * k), round(178.4 * k)
    im, gl = art.Image.new("RGB", (w, h), old.ALU), art.Image.new("L", (w, h), 120)
    mark = base.crop((round(45 * k), 0, round(105.6 * k), base.height)).resize((round(60.6 * k), h))
    mask = mark.convert("RGB").split()[2].point(lambda v: 255 if v > 220 else 0)
    im.paste((222, 224, 228), (w // 2 - mark.width // 2, 0), mask)
    gl.paste(222, (w // 2 - mark.width // 2, 0), mask)
    d = art.ImageDraw.Draw(im)
    d.rectangle((14 * k, h / 2 - 1.4, w - 14 * k, h / 2 + 1.4), fill=(84, 85, 86))
    return im, gl


def disk_label():
    """Top of the larger disk, 92 x 74 mm."""
    k = 6
    im, d = fi._blank(92, 74, k)
    d.text((4 * k, 3 * k), "Seagate", font=li._font(8 * k), fill=(20, 90, 60))
    for i, s in enumerate(("Barracuda 7200.8", "ST3250823AS", "250 Gbytes  7200 RPM  SATA", "+5V 0.72A  +12V 0.52A", "Product of China")):
        d.text((4 * k, (14 + i * 4.6) * k), s, font=li._font(round(3.4 * k), False), fill=old.INK)
    ni.marks(d, 52 * k, 6 * k, 8 * k, old.INK, ("ur", "tuv", "sa"))
    for i in range(3):
        ni.bars(d, 4 * k, (43 + i * 9) * k, 60 * k, 6 * k, 191 + i, old.INK)
    return im


def halve(path):
    im = art.Image.open(path)
    im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).save(path)


def artwork(a):
    galvanised(f"{a}/galv.png")
    halve(f"{a}/galv.png")
    guide = g5_guide_art.artwork()
    guide.resize((guide.width // 2, guide.height // 2), art.Image.LANCZOS).save(f"{a}/g5_guide.png")
    W, H = SIZE
    at = art.Atlas(W, H, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}
    pics = {"main": bb.main_board(), "card": card(), "cardback": card(True), "cpu": bb.processor_board(), "dimm": dimm(), "modem": bb.modem(), "contacts": bb.contacts(), "cap": cap(), "laser": old.laser(),
            "disk": disk_label(), "supply": old.supply_label(), "digits": old.digits(), "perf": o2.perforated(), "radiator": radiator(), "lcs": lcs(), "hub": hub()}  # fmt: skip

    def add(pic, metal=None):
        r = at.add(pic.convert("RGBA"))
        x, y = round(r[0] * W), round((1 - r[3]) * H)
        if metal:
            shine.paste(metal, (x, y))
        return r, (x, y)

    for name, v in sorted(pics.items(), key=lambda q: -(q[1][0] if isinstance(q[1], tuple) else q[1]).height):
        out[name] = add(*v)[0] if isinstance(v, tuple) else add(v)[0]
    for name, (c, gloss) in COLOURS.items():
        r, (x, y) = add(art.Image.new("RGB", (24, 24), c))
        shine.paste(gloss, (x, y, x + 24, y + 24))
        u, v = 6 / W, 6 / H
        out[name] = (r[0] + u, r[1] + v, r[2] - u, r[3] - v)
    at.im.convert("RGB").save(f"{a}/g5_inside.png")
    half = shine.resize((W // 2, H // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/g5_inside_mr.png")
    return {"inside": out}
