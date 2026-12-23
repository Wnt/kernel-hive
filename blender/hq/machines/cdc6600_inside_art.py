"""Drawn surfaces for the opened CDC 6600: face plates of the cordwood modules, their boards, the supply plates, and the wiring of the
chassis behind the left front doors. Everything is drawn here; photos were only looked at (cdc6600.sources.md, "Inside")."""

import random

import art
import inside_art as ia
from art import Image
from machines import cdc6600_wires_art as wires

YELLOW = (wires.YELLOW, (70, 62, 22))
OLIVE, TIN, PLATE, LABEL = (88, 82, 40), (176, 180, 180), (27, 28, 31), (112, 98, 104)
SCREWS = ((-38.0, 3.7), (37.6, 3.7), (-29.0, 2.7), (28.7, 2.7))  # along the plate, radius
POINTS = (-22.6, -15.2, -7.9, 5.7, 13.1, 20.5)  # test points
NAMES = ("TQ", "YT", "J84", "HB")
PINS = [(i - 7) * 3.81 for i in range(15)]
BOARD = (64.0, 62.0)

# colour, roughness, metalness of plain parts
FLAT = {
    "tin": ((186, 188, 188), 0.3, 0.8), "gold": ((196, 164, 88), 0.3, 0.8), "olive": ((88, 82, 40), 0.55, 0.0), "olivecut": ((146, 126, 76), 0.7, 0.0),
    "block": ((30, 32, 36), 0.6, 0.0), "cast": ((132, 134, 134), 0.45, 0.6), "plate": (PLATE, 0.5, 0.0), "collar": ((120, 100, 78), 0.35, 0.7), "teflon": ((236, 238, 240), 0.4, 0.0),
    "can": ((182, 180, 172), 0.28, 0.8), "rbody": ((120, 98, 84), 0.6, 0.0), "rred": ((178, 34, 34), 0.6, 0.0), "ryellow": ((214, 186, 40), 0.6, 0.0), "rblack": ((24, 24, 28), 0.6, 0.0),
    "rbrown": ((92, 58, 40), 0.6, 0.0), "rviolet": ((92, 78, 120), 0.6, 0.0), "rgreen": ((44, 104, 70), 0.6, 0.0), "rblue": ((44, 74, 140), 0.6, 0.0), "rsilver": ((176, 172, 160), 0.4, 0.5),
    "diode": ((206, 78, 40), 0.3, 0.0), "sleeve": ((130, 150, 176), 0.4, 0.0), "alu": ((168, 169, 166), 0.36, 0.5), "rib": ((150, 150, 146), 0.4, 0.5), "ribdark": ((84, 84, 82), 0.5, 0.4),
    "grey": ((139, 139, 130), 0.5, 0.2), "rivet": ((160, 124, 62), 0.35, 0.7), "void": ((12, 12, 14), 0.9, 0.0), "frame": ((211, 209, 201), 0.5, 0.15), "white": ((230, 228, 220), 0.45, 0.0),
    "hose": ((36, 37, 40), 0.55, 0.0), "copper": ((150, 92, 60), 0.35, 0.7), "lead": ((206, 204, 192), 0.5, 0.0), "wred": ((170, 40, 36), 0.5, 0.0), "wyellow": ((206, 178, 48), 0.5, 0.0),
    "iron": ((32, 31, 31), 0.5, 0.2), "tan": ((109, 103, 94), 0.55, 0.2),
}  # fmt: skip


def runs():
    """Bundles of the chassis behind the left front doors as they hang in serial 1: (colours, path, number of pairs, half width)."""
    return [
        ("orange", [(150, 345), (235, 372), (330, 412), (420, 404)], 26, 7),
        ("orange", [(150, 556), (226, 606), (330, 640), (452, 664), (560, 630), (640, 590)], 24, 6),
        ("white", [(764, 336), (706, 470), (672, 560), (628, 640), (596, 700)], 34, 9),
        ("white", [(552, 372), (540, 470), (462, 556), (444, 620), (500, 676), (640, 700)], 26, 7),
        ("white", [(784, 470), (774, 560), (730, 640), (690, 730)], 40, 10),
        (YELLOW, [(338, 332), (346, 420), (350, 560), (356, 680), (348, 760)], 60, 12),
        (YELLOW, [(338, 700), (280, 770), (222, 800), (200, 900)], 10, 4),
        ("red", [(214, 600), (208, 700), (198, 860), (186, 940)], 14, 5),
    ]


def module(name, k=6):
    """Face plate of a module, long side upright: 19.7 x 85.5 mm with the gaps round it."""
    q = k * 3
    w, h = 19.7, 85.5
    im = Image.new("RGB", (round(w * q), round(h * q)), (6, 6, 7))
    d = art.ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2

    def disc(z, r, c, dx=0.0):
        d.ellipse(((cx + dx - r) * q, (cy - z - r) * q, (cx + dx + r) * q, (cy - z + r) * q), fill=c)

    d.rectangle(((cx - 9.3) * q, (cy - 41) * q, (cx + 9.3) * q, (cy + 41) * q), fill=PLATE)
    if name == "blank":
        return im.resize((round(w * k), round(h * k)), Image.LANCZOS)
    d.rectangle(
        ((cx - 5) * q, (cy - 24.8) * q, (cx + 5) * q, (cy + 24.8) * q),
        fill=(20, 21, 24),
        outline=(5, 5, 6),
        width=round(0.5 * q),
    )
    d.rectangle(((cx - 4.6) * q, (cy - 3.1) * q, (cx + 4.6) * q, (cy + 3.1) * q), fill=LABEL)
    t = art.text(name, "Helvetica:bold", 3.6 * q, (236, 236, 234), 1)
    im.paste(t, (round(cx * q - t.width / 2), round(cy * q - t.height / 2)), t)
    for z, r in SCREWS:
        disc(z, r + 0.5, (10, 10, 11))
        disc(z, r, (168, 169, 168))
        disc(z + 0.6, r * 0.72, (212, 213, 212), -0.5)
        for a, b in ((0.62, 0.17), (0.17, 0.62)):
            d.rectangle(
                ((cx - r * a) * q, (cy - z - r * b) * q, (cx + r * a) * q, (cy - z + r * b) * q), fill=(70, 70, 72)
            )
    for z in POINTS:
        disc(z, 2.2, (9, 9, 10))
        disc(z, 1.85, (142, 120, 92))
        disc(z, 1.3, (238, 238, 236))
        disc(z, 0.55, (120, 88, 30))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def supply(k=2.4):
    """Black plate over a supply module on the module side: 165.4 x 171 mm, an aluminium label and four screws."""
    q = k * 3
    im = Image.new("RGB", (round(165.4 * q), round(171 * q)), (6, 6, 7))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0.6 * q, 0.6 * q, 164.8 * q, 170.4 * q), fill=(28, 29, 31))
    d.rectangle((52 * q, 52 * q, 100 * q, 62 * q), fill=(176, 175, 168))
    for i in range(3):
        d.line(
            (56 * q, (55 + 2.2 * i) * q, (92 - 7 * i) * q, (55 + 2.2 * i) * q), fill=(96, 96, 92), width=round(0.7 * q)
        )
    for x in (20, 134):
        for y in (32, 134):
            d.ellipse(((x - 3) * q, (y - 3) * q, (x + 3) * q, (y + 3) * q), fill=(206, 204, 198))
    return im.resize((round(165.4 * k), round(171 * k)), Image.LANCZOS)


def board(left, k=8):
    """Outer face of a module's board, connector edge down: tinned tracks from the pads of the pins, buses round three sides."""
    q = k * 2
    w, h = BOARD
    im = Image.new("RGB", (round(w * q), round(h * q)), OLIVE)
    d = art.ImageDraw.Draw(im)
    rnd = random.Random(7 + left)
    for i in range(0, round(w * 1.4)):  # glass cloth
        d.line((i * q / 1.4, 0, i * q / 1.4, h * q), fill=(94, 88, 45), width=2)
    for i in range(0, round(h * 1.4)):
        d.line((0, i * q / 1.4, w * q, i * q / 1.4), fill=(82, 76, 36), width=2)

    def line(pts, width=0.55):
        p = [(x * q, y * q) for x, y in (wires.curve(pts, 0.5) if len(pts) > 2 else pts)]
        d.line(p, fill=TIN, width=round(width * q), joint="curve")

    def pad(x, y, r=0.85):
        d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=(196, 199, 199))
        d.ellipse(
            ((x - r * 0.45) * q, (y - r * 0.45) * q, (x + r * 0.45) * q, (y + r * 0.45) * q), fill=(112, 114, 114)
        )

    line([(1.0, 57), (1.0, 1.2), (w - 1.0, 1.2), (w - 1.0, 57)][:2], 1.5)
    line([(1.0, 1.0), (w - 1.0, 1.0)], 1.6)
    line([(w - 1.0, 1.0), (w - 1.0, 57)], 1.5)
    for x in (2.2, w / 2, w - 2.2):
        d.ellipse(((x - 2.4) * q, -0.6 * q, (x + 2.4) * q, 4.2 * q), fill=TIN)
    small = art.font("Helvetica", 1.9 * q)
    for i, u in enumerate(PINS):
        x = w / 2 + u
        d.ellipse(((x - 1.55) * q, 56.6 * q, (x + 1.55) * q, 59.7 * q), fill=(190, 193, 193))
        d.ellipse(((x - 0.6) * q, 57.5 * q, (x + 0.6) * q, 58.8 * q), fill=(98, 100, 100))
        d.text((x * q, 60.9 * q), str(2 * i + 2 - left), font=small, fill=(190, 192, 186), anchor="mm")
        # tracks fan out: the outer pins serve the sides, the inner ones run up the middle
        far = abs(i - 7)
        top = (46 - 5 * (7 - far)) if far > 2 else 24 - 5 * (2 - far) + rnd.uniform(-2, 2)
        s = -1 if i < 7 else 1
        e = x + (s * (1.5 + 0.5 * (7 - far)) if far > 2 else rnd.uniform(-5, 5))
        line(
            [
                (x, 58),
                (x + (e - x) * 0.25, 58 - (58 - top) * 0.35),
                (x + (e - x) * 0.6, 58 - (58 - top) * 0.75),
                (e, top),
            ]
        )
        pad(e, top)
    for s in (0, 1):  # rows of joints at both sides, with short links and stubs to the bus
        for i in range(17):
            y = 5.5 + 3.0 * i
            b = 1.2 if s == 0 else w - 1.2
            t = 1 if s == 0 else -1
            if i % 2 == 0:
                line([(b, y), (b + t * 2.2, y)], 0.7)
                pad(b + t * 2.4, y)
            xs = sorted(rnd.sample(range(4, 15), 3))
            pts = [(b + t * x, y + rnd.uniform(-0.9, 0.9)) for x in xs]
            if rnd.random() < 0.75:
                line(pts[:2])
            if rnd.random() < 0.4:
                line([pts[1], pts[2]])
            if rnd.random() < 0.35 and i < 15:
                line([pts[2], (pts[2][0] + t * 0.8, y + 1.6), (pts[2][0], y + 3.2)])
            for p in pts:
                pad(*p)
        for i in range(4):
            x = (19 + 3.4 * i) if s == 0 else w - 19 - 3.4 * i
            line([(x, 1.2), (x, 5.0 + (i % 2))], 0.5)
            pad(x, 5.4 + (i % 2))
            pad(x + 0.8, 9 + 2 * (i % 3))
    d.text((w * 0.56 * q, 44 * q), "TQ", font=art.font("Helvetica", 2.4 * q), fill=(190, 192, 186), anchor="mm")
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def digit(s, k=4):
    """Hand-painted number on the top band of a chassis."""
    im = Image.new("RGB", (round(26 * k), round(48 * k)), FLAT["alu"][0])
    t = art.text(s, "Helvetica:bold", 44 * k, (26, 26, 28), 1)
    im.paste(t, (round(im.width / 2 - t.width / 2), round(im.height / 2 - t.height / 2)), t)
    return im


def artwork(a):
    """cdc6600_inside.png with its shine, and a smaller copy of the closed model's sheet: the opened machine has two wirings to carry."""
    pics = [("supply", supply()), ("board0", board(0)), ("board1", board(1)), ("one", digit("1")), ("two", digit("2"))]
    pics += [("mod_" + n, module(n)) for n in (*NAMES, "blank")]
    pics += [
        ("pair_" + n, wires.strip(YELLOW if n == "yellow" else n))
        for n in ("yellow", "white", "orange", "red", "black", "purple")
    ]
    path = f"{a}/cdc6600_inside.png"
    tall = wires.draw(1.3, runs(), 1965)  # stands at the left of the sheet, the rest in a column beside it
    size, x0 = (1536, 2176), tall.width + 8
    side = (size[0] - x0, size[1])
    uv, rects = ia.pack(pics, path, side, {n: c for n, (c, _, _) in FLAT.items()})
    sheet = Image.new("RGB", size, (40, 40, 42))
    sheet.paste(Image.open(path), (x0, 0))
    sheet.paste(tall, (4, 4))
    sheet.save(path)
    f = lambda u: (x0 + u * side[0]) / size[0]  # noqa: E731
    uv = {n: (f(u), v) for n, (u, v) in uv.items()}
    rects = {n: ((f(r[0]), r[1], f(r[2]), r[3]), q) for n, (r, q) in rects.items()}
    rects["left_wires"] = (
        (4 / size[0], 1 - (4 + tall.height) / size[1], (4 + tall.width) / size[0], 1 - 4 / size[1]),
        tall.width / tall.height,
    )
    shine = Image.new("RGB", size, (255, 140, 0))
    d = art.ImageDraw.Draw(shine)
    for n, (_, rough, metal) in FLAT.items():
        x, y = uv[n][0] * size[0], (1 - uv[n][1]) * size[1]
        d.rectangle((x - 12, y - 12, x + 12, y + 12), fill=(255, round(rough * 255), round(metal * 255)))
    shine.save(f"{a}/cdc6600_inside_shine.png")
    im = Image.open(f"{a}/cdc6600_print.png").convert("RGB")
    im.paste((105, 107, 110), (0, 2362, im.width, im.height))  # keycaps: the console is a unit of its own
    im.resize((1536, 2304), Image.LANCZOS).save(f"{a}/cdc6600_open_print.png")
    return {"in_uv": uv, "in_rects": rects}
