"""Printed matter of the AlphaServer GS320, drawn (never copied) after the photos and figures in gs320.sources.md. Small print that cannot
be read, serial numbers and warning texts in full are left out."""

import art
import ports as pt

from machines import es40_art as es
from machines import onyx_art as old

Sheet, cross = old.Sheet, old.cross
INK, PALE = (24, 25, 28, 255), (196, 200, 206, 255)
QBB = {
    "blue": "#1d6fc0",
    "green": "#00a651",
    "orange": "#f58220",
    "brown": "#7b3f00",
}  # colours of the four system boxes
KEYS = {
    "red": "#d3123c",
    "yellow": "#f2e51c",
    "oran": "#ef6a1f",
    "lblue": "#2f6fd0",
    "grey": "#d3d3d6",
    "teal": "#1c7a5c",
    "purp": "#7a3aa0",
}  # of the module slots
PLAIN = {
    "black": "#17181a", "void": "#08090a", "white": "#e4e4de", "steel": "#b9bcbd", "cord": "#222326", "ivory": "#d8d3bd", "module": "#25272b", "lever": "#1b1c1f", "tape": "#c9cdd0",
    "gold": "#b9964a", "hose": "#8f9391", "magenta": "#a01c4a", "shade": "#39434f", "pcb": "#1f6a43", "grille": "#0f1113", "fan": "#141517", "ledoff": "#4a4d50", **QBB, **KEYS,
}  # fmt: skip


def grille(w, h, pitch=(5.4, 4.0), bg=(83, 97, 113), k=5):
    """Steel front with upright slots in staggered rows, as on the supplies."""
    s = Sheet(w, h, k, (*bg, 255))
    y, j = 3.0, 0
    while y < h - 3:
        x = 3.0 + (pitch[0] / 2 if j % 2 else 0)
        while x < w - pitch[0]:
            s.d.rectangle([v * s.k for v in (x, y, x + pitch[0] - 1.1, y + pitch[1] - 1.5)], fill=(14, 15, 17, 255))
            x += pitch[0]
        y += pitch[1]
        j += 1
    return s.done()


def symbols():
    """The signs of the control panel, from figure 2-20 of the user's guide."""
    out = {}

    def new():
        return Sheet(6, 6, 24, (60, 62, 68, 0))

    c = (62, 64, 70, 255)

    def ring(s, r=2.1, t=0.42):
        s.d.ellipse([v * s.k for v in (3 - r, 3 - r, 3 + r, 3 + r)], outline=c, width=round(t * s.k))

    s = new()
    s.d.rounded_rectangle([v * s.k for v in (1.8, 2.9, 4.2, 5.2)], 0.5 * s.k, fill=c)
    s.d.arc([v * s.k for v in (2.05, 0.8, 3.95, 4.4)], 180, 360, c, round(0.5 * s.k))
    out["s_lock"] = s.done()
    s = new()
    ring(s)
    s.d.line(
        [(x * s.k, y * s.k) for x, y in ((1.2, 3.5), (2.5, 3.5), (2.5, 2.4), (3.5, 3.6), (3.5, 2.5), (4.8, 2.5))],
        fill=c,
        width=round(0.35 * s.k),
    )
    out["s_power"] = s.done()
    s = new()
    ring(s)
    s.d.polygon([(x * s.k, y * s.k) for x, y in ((1.9, 2.3), (4.1, 2.3), (3, 4.2))], outline=c, width=round(0.35 * s.k))
    out["s_halt"] = s.done()
    s = new()
    ring(s, 1.7)
    out["s_off"] = s.done()
    s = new()
    s.d.rectangle([v * s.k for v in (2.78, 1.2, 3.22, 4.8)], fill=c)
    out["s_on"] = s.done()
    return out


def legend():
    """Table on the frame over the power cabinet: what the signs of the panel mean (photo of a GS80)."""
    s, w = Sheet(82, 56, 12), PALE
    s.text("Operator Control Panel", 3, 5, 3.4, "Helvetica:bold:oblique", "lm", w)
    s.d.rectangle([v * s.k for v in (1, 9.5, 81, 55)], outline=w, width=round(0.35 * s.k))
    for i, (head, rows) in enumerate(
        (
            (("Keylock:",), ("Off", "On", "Secure")),
            (("Push", "Switches:"), ("Halt", "Fault", "Reset")),
            (("LEDs:",), ("Secure", "Power", "Halt")),
        )
    ):
        x = 3 + 26.5 * i
        for j, t in enumerate(head):
            s.text(t, x + 1, 13.5 + 3.6 * j, 2.6, "Helvetica:bold:oblique", "lm", w)
        for j, t in enumerate(rows):
            s.text(t, x + 9, 25 + 11 * j, 2.7, "Helvetica:bold:oblique", "lm", w)
            s.d.ellipse(
                [v * s.k for v in (x + 1.5, 23.4 + 11 * j, x + 4.9, 26.8 + 11 * j)], outline=w, width=round(0.35 * s.k)
            )
        if i:
            s.d.line([(x - 1.5) * s.k, 10 * s.k, (x - 1.5) * s.k, 55 * s.k], fill=w, width=round(0.3 * s.k))
    return s.done()


def silver_logo():
    im = es.compaq(0.7)
    out = art.Image.new("RGBA", im.size, (214, 217, 220, 0))
    out.putalpha(im.getchannel("A"))
    return out


def sockets(kind):
    """Face of one outlet in the AC box: a C19 or a C13."""
    w, h = (26, 21) if kind == "c19" else (15.5, 21)
    s = Sheet(w, h, 10, (18, 19, 21, 255))
    if kind == "c19":
        s.d.rounded_rectangle(
            [v * s.k for v in (2, 2.5, 24, 18.5)], 2 * s.k, outline=(84, 86, 90, 255), width=round(0.5 * s.k)
        )
        pins = ((8, 8), (18, 8), (13, 13))
    else:
        s.d.polygon(
            [(x * s.k, y * s.k) for x, y in ((2, 2), (10, 2), (13.5, 5.5), (13.5, 15.5), (10, 19), (2, 19))],
            outline=(84, 86, 90, 255),
            width=round(0.5 * s.k),
        )
        pins = ((9.5, 6.5), (9.5, 14.5), (5.5, 10.5))
    for x, y in pins:
        s.d.rectangle(
            [
                v * s.k
                for v in (
                    (x - 2.2, y - 0.8, x + 2.2, y + 0.8) if kind == "c19" else (x - 1.8, y - 0.7, x + 1.8, y + 0.7)
                )
            ],
            fill=(2, 2, 3, 255),
            outline=(60, 62, 66, 255),
        )
    return s.done()


def pci_rear(w=424, h=104):
    """Rear of a PCI box: fourteen slots with their brackets, the two riser places and the standard board at the right."""
    s = Sheet(w, h, 4, (176, 181, 184, 255))
    for i in range(18):
        x = 8 + i * 22.6
        board = i in (4, 13)
        s.d.rectangle(
            [v * s.k for v in (x, 4, x + 20.4, h - 5)],
            fill=(150, 156, 160, 255) if board else (196, 200, 202, 255),
            outline=(66, 70, 74, 255),
            width=round(0.8 * s.k),
        )
        if board:
            for y in (12, 56):
                s.d.rectangle([v * s.k for v in (x + 6, y, x + 13, y + 34)], fill=(26, 27, 30, 255))
        elif i == 17:
            for y in (10, 34, 58):
                s.d.rounded_rectangle([v * s.k for v in (x + 6, y, x + 14, y + 17)], 2 * s.k, fill=(28, 30, 34, 255))
        else:
            for j in range(9):
                s.d.rectangle([v * s.k for v in (x + 7.5, 14 + j * 8.4, x + 13, 19 + j * 8.4)], fill=(74, 78, 82, 255))
        s.d.ellipse([v * s.k for v in (x + 8, 5, x + 12, 9)], fill=(120, 126, 130, 255))
    return s.done()


def ports01():
    s = Sheet(46, 20, 10, (232, 232, 228, 255))
    s.text("Port 1", 4, 6, 3.4, "Helvetica", "lm", INK)
    s.text("Port 0", 4, 14, 3.4, "Helvetica", "lm", INK)
    return s.done()


def holes():
    """A length of the 19 inch rails: round holes, 15.9 and 12.7 mm apart."""
    s = Sheet(8, 177.8, 6)
    for i in range(4):
        for d in (6.35, 22.25, 38.1):
            y = i * 44.45 + d
            s.d.ellipse([v * s.k for v in (0.7, y - 3.3, 7.3, y + 3.3)], fill=(20, 21, 24, 255))
    return s.done()


def artwork(a):
    old.tiles(a)
    out, dt = {}, art.Atlas(2048, 1600, pad=8)
    at = art.Atlas(2048, 1400, bg=(30, 31, 34, 255), pad=8)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic.convert("RGBA")), pic.width / pic.height)

    put("compaq", es.compaq(0.9))
    put("logo", silver_logo())
    n = art.text("AlphaServer GS320", "Lato:italic", 118, (112, 116, 124), 0, 1.0)
    put("name", n.crop(n.getbbox()))
    put("alphapowered", es.powered())
    for k, v in symbols().items():
        put(k, v)
    put("legend", legend())
    put("cross", cross())
    put("holes", holes())
    put("ports01", ports01())
    line = art.Image.new("RGBA", (24, 24), (70, 73, 80, 255))
    put("line", line)
    put("supply", grille(136, 138), at)
    put("pci_supply", grille(206, 118, (5.0, 4.6)), at)
    put("pci_rear", pci_rear(), at)
    put("c19", sockets("c19"), at)
    put("c13", sockets("c13"), at)
    put("db25", pt.face_art(39.3, 8.7, pt.rows(25)), at)
    put("d9", pt.face_art(17.3, 8.7, pt.rows(9)), at)
    put("minidin", pt.minidin_art(9.6, 6), at)
    out["patch"] = {}
    for name, col in PLAIN.items():
        r = at.add(art.Image.new("RGBA", (12, 12), (*bytes.fromhex(col[1:]), 255)))
        out["patch"][name] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    dt.im.save(f"{a}/gs320_decals.png")
    at.im.convert("RGB").save(f"{a}/gs320_prints.png")
    return out


__all__ = ["artwork"]
