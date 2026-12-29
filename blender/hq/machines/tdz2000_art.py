"""Prints of the closed TDZ 2000: badges, port plate, sockets, labels and plain colours, all drawn. Serial numbers and bar codes of the
filmed machine are left out."""

import art
import ports

from machines import dn3500_art as sister
from machines import tdz2000_marks as marks

SWATCH = {
    "void": "#050507", "dark": "#1d1d20", "black": "#17181b", "drive": "#101319", "driveb": "#1a1e27", "plug": "#1c1c1e", "white": "#e3e5e0", "steel2": "#9b9ea2", "grey": "#6e7277", "ribbon": "#9a9da4", "oval": "#5a3058", "badge": "#9fb0d8", "ring": "#10131f",
    "glass_power": "#28402c", "glass_disk": "#28402c", "glass_cd": "#28402c", "glass_fd": "#28402c", "paper": "#dcdcd6", "disc": "#b9bcc4", "standby": "#26356f", "fanb": "#121316", "gold": "#b7924a", "vga": "#2b4fae",
}  # fmt: skip
INK = (38, 40, 46)


def number(k=15):
    im = art.Image.new("RGB", (round(20 * k), round(6 * k)), marks.BLUE)
    sister.fit(im, "2000", sister.BOLD, (0.4 * k, 0.4 * k, 19.6 * k, 5.6 * k), (214, 218, 224))
    return im


def model(k=15, w=46.8, h=19.2):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (92, 38, 74))
    sister.fit(im, "TDZ 2000", sister.BOLD, (8.2 * k, 6.6 * k, 38.6 * k, 12.6 * k), marks.WHITE)
    return im


def triangle(k=30):
    """Eject mark of the CD-ROM drive, darker than its case."""
    im = art.Image.new("RGB", (round(4 * k), round(4 * k)), "#101319")
    d = art.ImageDraw.Draw(im)
    d.polygon([(2 * k, 0.3 * k), (3.9 * k, 2.3 * k), (0.1 * k, 2.3 * k)], fill=(58, 62, 72))
    d.rectangle((0.1 * k, 2.8 * k, 3.9 * k, 3.7 * k), fill=(58, 62, 72))
    return im


PLATE = (50.0, 79.0, 206.5, 371.5)  # white port plate: x, z above the case bottom + 15 (tower frame)


def plate_icons(k=10):
    """Icons beside the sockets, as the video shows them on the white plate; seen from behind, so + x lies to the left."""
    x0, x1, z0, z1 = PLATE
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((z1 - z0) * k)), (226, 230, 226))
    d = art.ImageDraw.Draw(im)

    def p(x, z):
        return ((x1 - x) * k, (z1 - z) * k)

    def box(x, z, w, h, fill=None, line=INK, width=3):
        a, b = p(x + w / 2, z + h / 2)
        d.rectangle((a, b, a + w * k, b + h * k), fill=fill, outline=line, width=width)

    for i in range(3):  # keyboard
        for j in range(5):
            box(76.4 - j * 1.1, 350 - i * 1.1, 0.8, 0.8, INK)
    box(74.2, 349, 6.6, 4.2)
    d.ellipse((*p(65.4, 353.5), *p(62.2, 348.4)), outline=INK, width=3)  # mouse
    d.line((*p(63.8, 353.5), *p(63.8, 355.4)), fill=INK, width=3)
    box(52.0, 339, 1.8, 3.0)  # printer
    box(52.0, 341.4, 1.2, 1.6)
    for z, s in ((311.5, "COM1"), (298.5, "COM2")):
        t = art.text(s, sister.BOLD, round(1.9 * k), INK, 1)
        d.bitmap(tuple(round(v) for v in p(77.4 if s == "COM1" else 58.4, z)), t.split()[3], fill=INK)
    for x, z in ((74.6, 298.6), (71.4, 298.6), (73.0, 301.0)):  # network
        box(x, z, 1.9, 1.5)
    d.line((*p(74.6, 299.8), *p(71.4, 299.8)), fill=INK, width=3)
    d.line((*p(77.4, 268.0), *p(77.4, 274.0)), fill=INK, width=3)  # USB
    d.ellipse((*p(78.0, 268.6), *p(76.8, 267.4)), fill=INK)
    d.polygon([p(77.4, 275.4), p(76.7, 273.8), p(78.1, 273.8)], fill=INK)
    d.ellipse((*p(66.6, 257.2), *p(64.8, 255.4)), fill=INK)  # microphone
    d.line((*p(65.7, 255.4), *p(65.7, 253.0)), fill=INK, width=4)
    for z, turn in ((243.7, 1), (232.0, -1)):  # waves in and out
        for r in (0.9, 1.7, 2.5):
            a, b = p(65.4 + r, z + r), p(65.4 - r, z - r)
            d.arc((*a, *b), 300 if turn > 0 else 120, 60 if turn > 0 else 240, fill=INK, width=3)
    return im


def approval(k=16):
    """Strip beside the port plate: approval marks as far as the video shows them."""
    im = art.Image.new("RGB", (round(7.5 * k), round(27 * k)), (176, 178, 178))
    d = art.ImageDraw.Draw(im)
    for y, r in ((4.6, 2.6), (17.0, 2.4)):
        c = 3.75 * k
        d.ellipse((c - r * k, y * k - r * k, c + r * k, y * k + r * k), outline=INK, width=4)
        sister.fit(im, "UL", sister.BOLD, (c - 1.3 * k, (y - 1.1) * k, c + 1.3 * k, (y + 1.1) * k), INK)
    for i in range(3):
        d.rectangle((1.6 * k, (8.6 + 1.2 * i) * k, (5.9 - i) * k, (9.0 + 1.2 * i) * k), fill=(112, 114, 116))
    sister.fit(im, "CE", sister.SANS, (1.4 * k, 22.0 * k, 6.1 * k, 25.2 * k), INK)
    return im


def rating(k=12):
    """Label under the large fan, wording as the video shows it; the serial number is left out."""
    im = art.Image.new("RGB", (42 * k, 31 * k), (196, 197, 196))
    d = art.ImageDraw.Draw(im)
    for s, y, h, a, b in (
        ("Made in USA with US", 2.0, 3.0, 5, 37), ("and non US Components", 5.4, 3.0, 4, 38), ("100-240 VAC", 9.2, 2.2, 12, 30), ("50-60HZ 10/6 AMP", 11.9, 2.2, 9, 33),
    ):  # fmt: skip
        sister.fit(im, s, sister.BOLD, (a * k, y * k, b * k, (y + h) * k), INK)
    for i, (a, b) in enumerate(
        ((3, 35), (3, 39), (5, 38), (5, 37), (5, 33), (5, 12))
    ):  # the small print of the FCC rules
        x = a
        while x < b:
            e = min(b, x + 1.4 + (i * 7 + round(x * 3)) % 4 * 0.7)
            d.rectangle((x * k, (16 + 1.9 * i) * k, e * k, (17.1 + 1.9 * i) * k), fill=(96, 98, 102))
            x = e + 0.6
    return im


def usb(k=18):
    im = art.Image.new("RGB", (round(5.6 * k), round(13 * k)), (26, 27, 29))
    d = art.ImageDraw.Draw(im)
    d.rectangle((1.2 * k, 1.2 * k, 3.2 * k, 11.8 * k), fill=(222, 224, 222))
    return im


def bnc():
    im = ports.face_art(8.8, 8.8, bg=(150, 146, 128))
    d, k = art.ImageDraw.Draw(im), im.width / 8.8
    for r, c in ((3.6, (96, 90, 70)), (2.5, (206, 204, 192)), (0.9, (150, 120, 52)), (0.4, (30, 24, 12))):
        d.ellipse(((4.4 - r) * k, (4.4 - r) * k, (4.4 + r) * k, (4.4 + r) * k), fill=c)
    return im


def hd15():
    rows = ((-0.6, 1.98), (0.6, 0.0), (-0.6, -1.98))
    pins = [((i - 2) * 2.29 + dx, z, 0.5) for dx, z in rows for i in range(5)]
    w, h, _s = ports.DSUB[9]
    return ports.face_art(w + 0.4, h + 0.4, pins, bg=(40, 72, 156))


def artwork(a):
    sister.zinc(f"{a}/tdz_zinc.png")
    out = {"swatch": {}}
    dt = art.Atlas(256, 256, pad=5)
    pt = art.Atlas(2048, 2048, bg=(24, 24, 26, 255), pad=6)

    pics = {}

    def put(name, pic):
        pics[name] = pic

    out["cross"] = (dt.add(sister.cross()), 1.0)
    dt.im.save(f"{a}/tdz_decals.png")
    put("z", marks.z_oval())
    put("tdz", marks.tdz_oval())
    put("model", model())
    put("number", number())
    put("eject", triangle())
    put("plate", plate_icons(6))
    put("approval", approval())
    put("rating", rating())
    put("usb", usb())
    put("bnc", bnc())
    put("hd15", hd15())
    put("scsi", ports.scsi50_art())
    put("minidin", ports.minidin_art(9.6, 6))
    for n in (9, 15, 25):
        w, h, _s = ports.DSUB[n]
        put(f"d{n}", ports.face_art(w + 0.4, h + 0.4, ports.rows(n), bg=(36, 36, 38)))
    for n, pic in sorted(pics.items(), key=lambda q: -q[1].height):
        out[n] = (pt.add(pic), pic.width / pic.height)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/tdz_prints.png")
    return out
