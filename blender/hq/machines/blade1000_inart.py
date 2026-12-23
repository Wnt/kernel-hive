"""Printed matter for the inside of the Sun Blade 1000: boards, chip tops, the covers of the processor modules and labels in one opaque
atlas, `b1k_inside.png`, together with what the enclosure shares with the Ultra 80 (ultra80_frame_art.py). All of it is drawn from
blade1000_layout.py; serial numbers, dates and owners' stickers of single machines are left out."""

import math
import random

import sun_mark
from machines import blade1000_layout as lay
from machines import ultra80_art as ua
from machines import ultra80_frame_art as shared
from machines import ultra80_inart as ui
from machines.ibm5160_open_art import mix, pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

OLIVE, MOSS = (34, 46, 30), (74, 88, 56)
# board: base, copper, px a mm; the drawing functions of the Ultra 80 look their boards up here
ui.LOOK.update(
    {
        "b1main": (OLIVE, MOSS, 5.0),
        "b1cpu": ((18, 74, 82), (52, 118, 124), 4.0),
        "b1audio": ((22, 50, 42), (42, 80, 64), 4.0),
    }
)
COLOURS = {**ui.COLOURS, "sleeve": (44, 40, 40), "sleevebrown": (88, 46, 38), "orange": (232, 150, 34), "grey": (128, 130, 132), "socket": (84, 56, 46), "latch": (104, 100, 190),
           "hole": (14, 14, 16)}  # fmt: skip
PURPLE = shared.PURPLE


def board(b):
    im = ui.board(b)
    if b.name != "b1main":
        return im
    k = ui.LOOK[b.name][2]
    d = ImageDraw.Draw(im)
    for h0, h1 in ((186, 299), (25, 89)):  # rows of test contacts at the front edge
        for j in range(int((h1 - h0) / 2.0)):
            y = b.h - h0 - 1 - 2.0 * j
            d.rectangle([(b.w - 6.5) * k, (y - 0.65) * k, b.w * k, (y + 0.65) * k], fill=(206, 196, 150))
    return im


def screwhead(d, x, y, r, k):
    d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=(172, 176, 172), outline=(90, 94, 90))


def solder_side(b, k=4):
    """Solder side of a processor module, seen from it: read from suoritin-ft6002-1.png. The labels keep only their bars."""
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), (18, 44, 40))
    d, r = ImageDraw.Draw(im), random.Random(5)
    for x0, x1, y0, y1, n, light in ((60, 175, 4, 22, 260, 0.6), (180, 236, 8, 98, 150, 0.5), (66, 82, 20, 98, 130, 0.8), (158, 172, 20, 98, 130, 0.8), (4, 52, 12, 92, 210, 0.6), (30, 210, 2, 6, 90, 0.7)):  # fmt: skip
        for _ in range(n):  # rows of tiny parts
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            col = mix((18, 44, 40), (206, 210, 200), light * r.uniform(0.5, 1))
            for j in range(r.choice((1, 2, 4))):
                d.rectangle([x * k, (y + 1.5 * j) * k, (x + 1.6) * k, (y + 1.5 * j + 0.8) * k], fill=col)
    for x in range(8, int(b.w) - 6, 3):
        for y in range(4, int(b.h) - 4, 3):
            d.point((x * k, y * k), fill=(120, 124, 96))
    for x, y in ((234, 6), (234, 26), (234, 52), (5, 6), (5, 26), (5, 50)):
        screwhead(d, x, y, 2.4, k)
    for x, y, w, h in ((14, 8, 27, 11), (60, 1.5, 33, 6.5)):
        d.rounded_rectangle([x * k, y * k, (x + w) * k, (y + h) * k], 4, fill=(226, 228, 226))
        shared.bars(d, x + 2, y + 1.4, w - 4, h * 0.5, k, x)
    for j in range(170):  # contacts under the two connectors
        x = 11 + j * 1.24
        if abs(x - 115) > 3:
            d.rectangle([x * k, (b.h - 5) * k, (x + 0.7) * k, (b.h - 1.5) * k], fill=(176, 172, 140))
    return im


def warning(d, x, y, k):
    """White frame with a yellow triangle and somebody reading the manual, 77 x 26 mm, after the Commons photo."""
    ink, w = (232, 232, 240), max(2, round(0.45 * k))

    def p(*q):
        return [((x + a) * k, (y + b) * k) for a, b in q]

    d.line(p((0, 0), (77, 0), (77, 25.6), (0, 25.6), (0, 0)), fill=ink, width=w)
    d.polygon(p((5.5, 20.4), (21.5, 20.4), (13.5, 4.8)), fill=(238, 204, 52))
    d.line(p((13.5, 10), (13.5, 15.6)), fill=(120, 100, 40), width=w)
    d.ellipse([*p((12.9, 17))[0], *p((14.1, 18.2))[0]], fill=(120, 100, 40))
    d.ellipse([*p((47, 3.4))[0], *p((55, 11.4))[0]], outline=ink, width=w)  # head
    d.line(p((55.5, 11), (60.5, 14), (62, 25)), fill=ink, width=w, joint="curve")
    d.line(p((48.5, 11.4), (47, 16), (45, 25)), fill=ink, width=w, joint="curve")
    d.line(p((60, 19), (50, 23), (42.5, 18.5), (44, 16), (50.5, 19), (56, 15.6)), fill=ink, width=w, joint="curve")
    d.line(p((34.5, 9), (42.5, 7.6), (45, 17.6), (37, 19.4), (34.5, 9)), fill=ink, width=w, joint="curve")  # booklet
    d.line(p((34.5, 9), (31.6, 11), (34.4, 20.6), (37, 19.4)), fill=ink, width=w, joint="curve")
    d.arc([*p((37, 10.6))[0], *p((41, 14))[0]], 180, 60, fill=ink, width=w)


def cover(k=9):
    """Face of a processor module's cover, 240 x 45.5 mm, its rear end at the left. Places from Sun's straight photo."""
    w, h = 240.0, 45.5
    im = Image.new("RGB", (round(w * k), round(h * k)), PURPLE)
    d = ImageDraw.Draw(im)
    arch = [(14 + 212 * i / 40, 34.4 - 5.4 * math.sin(math.pi * i / 40)) for i in range(41)]
    d.line([(x * k, y * k) for x, y in arch], fill=mix(PURPLE, (0, 0, 0), 0.28), width=round(0.5 * k))
    d.line([(x * k, (y + 0.6) * k) for x, y in arch], fill=mix(PURPLE, (255, 255, 255), 0.14), width=round(0.4 * k))
    warning(d, 14.6, 3.8, k)
    for off, ink in ((0.35, mix(PURPLE, (255, 255, 255), 0.22)), (0.0, (52, 48, 100))):  # mark pressed into the plastic
        m = sun_mark.brand(round(18.5 * k / 1.19), ink)
        m = m.resize((round(44 * k), round(44 * k * m.height / m.width)))
        im.paste(m, (round((97 + off) * k), round((8.4 + off) * k)), m)
    m = ua.driven(ink=(232, 232, 240))
    m = m.resize((round(21 * k), round(21 * k * 11 / 24)))
    im.paste(m, (round(205 * k), round(11.6 * k)), m)
    for n, (a, b) in enumerate(lay.WINDOWS):
        d.rectangle([a * k, 36.6 * k, b * k, 44 * k], fill=(16, 20, 22))
        d.rectangle([(a + 1.6) * k, 38.2 * k, (b - 0.5) * k, 43.4 * k], fill=(22, 74, 62))
        d.rectangle([(a + 3 + n % 3) * k, 38.6 * k, (a + 5 + n % 3) * k, 42.6 * k], fill=(150, 158, 154))
        d.line([(a * k, 36.6 * k), (b * k, 36.6 * k)], fill=(44, 40, 84), width=round(0.6 * k))
    return im


def digit(n, k=12):
    """Number of a processor slot, pressed into the shroud."""
    im = Image.new("RGB", (6 * k, 8 * k), PURPLE)
    ImageDraw.Draw(im).text((3 * k, 4 * k), str(n), font=ui.sans(6.4 * k, False), fill=(52, 48, 100), anchor="mm")
    return im


def id_label(k=9):
    """Orange label on the chip that keeps the machine's address; its number is left out."""
    im = Image.new("RGB", (26 * k, 11 * k), COLOURS["orange"])
    d = ImageDraw.Draw(im)
    shared.bars(d, 4, 3.4, 18, 4.2, k, 77)
    d.rectangle([0, 0, 26 * k - 1, 11 * k - 1], outline=(180, 110, 20), width=3)
    return im


def plain_sticker(k=10):
    im = Image.new("RGB", (18 * k, 13 * k), (226, 228, 226))
    shared.bars(ImageDraw.Draw(im), 2.5, 3.4, 13, 5, k, "b1k")
    return im


def floor_label(k=5):
    """Chassis label on the floor of the board side, from the Commons photo. Its serial number and date are left out."""
    im = Image.new("RGB", (100 * k, 50 * k), (222, 223, 218))
    d = ImageDraw.Draw(im)
    d.text((50 * k, 9 * k), "EXCALIBUR CHASSIS", font=ui.sans(6 * k), fill=(48, 50, 52), anchor="mm")
    shared.bars(d, 14, 24, 72, 16, k, "b1k chassis")
    return im


def sheet_inside(k=2):
    """Inside of the access panel: bare sheet with its row of welds."""
    w, h = ui.LINING
    im = Image.new("RGB", (round(w * k), round(h * k)), shared.ZINC)
    d = ImageDraw.Draw(im)
    for i in range(20):
        for x, y in ((30, 18 + 21 * i), (477, 22 + 21 * i), (26 + 28 * i, 13)):
            if y < h - 6 and x < w - 6:
                d.ellipse([(x - 1.4) * k, (y - 1.4) * k, (x + 1.4) * k, (y + 1.4) * k], fill=(104, 112, 115))
    return im


def disk_face(k=11):
    """The shared front of a disk carrier without the Ultra 80's part number."""
    im = shared.disk_face(k)
    ImageDraw.Draw(im).rectangle([24 * k, 13 * k, 44 * k, 15.4 * k], fill=(226, 230, 236))
    return im


def disk_label(k=6):
    """Plain label: size, speed and bus as in the service manual."""
    im, d = shared.canvas(74.0, 52.0, k, (196, 200, 202))
    shared.say(d, 4, 8, "HARD DISK DRIVE", 3.2, (40, 42, 46), k, "lm")
    shared.say(d, 4, 18, "18 GB   10000 RPM", 2.4, (50, 52, 56), k, "lm", False)
    shared.say(d, 4, 25, "FC-AL", 2.4, (50, 52, 56), k, "lm", False)
    shared.bars(d, 4, 40, 52, 7, k, 21)
    return im


def artwork(a):
    bs = lay.boards()
    pics = {b.name: board(b) for b in bs} | {
        b.name + "_b": solder_side(b) if b.name == "b1cpu" else ui.back(b) for b in bs
    }
    for b in bs:
        for i in b.items:
            if i["kind"] == "box" and i["text"]:
                pics[f"ic:{b.name}:{i['text'][-1]}"] = ui.chip_top(i)
    pics |= {"dimm_f": ui.dimm(), "dimm_r": ui.dimm(False), "dimmlabel": plain_sticker(), "slot_ivory": ui.slot(94, 128, "ivory", gaps=(0.36, 0.52)), "slot_socket": ui.slot(80, 112, "socket"),
             "slot_black": ui.slot(80, 105, "black"), "cover": cover(), "digit0": digit(0), "digit1": digit(1), "idlabel": id_label(), "tiles": ui.tiles(), "m_lining": sheet_inside(), "floorlabel": floor_label()}  # fmt: skip
    pics |= {n: p for n, p in shared.pictures().items() if n not in ("f_cd", "f_fd")}
    pics |= {"f_disk": disk_face(), "f_disklabel": disk_label()}
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 4096
    at, used = pack(pics, w, 6000)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        e = 9 if n.startswith("digit") else 0  # its ground runs on into the shroud: no edge may show
        r = [(x + e) / w, 1 - (y + p.height - e) / h, (x + p.width - e) / w, 1 - (y + e) / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/b1k_inside.png")
    print("[hq] b1k_inside used", used)
    return {"b1k": {"rects": rects, "patch": patch}}
