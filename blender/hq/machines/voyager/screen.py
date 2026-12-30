"""Picture on the SPARCstation Voyager's panel: HotJava's welcome page on the CDE desktop, 1024 x 768.

Drawn here from the layout seen in two photos of the machine (A and E in sources.md); the mascot and the cup are plain
shapes of our own. Run with the system Python: screen.py OUT.webp
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import art
import sun_mark

W, H, Q = 1024, 768, 2
DESK, FRAME, LIGHT, DARK = (93, 137, 196), (174, 190, 208), (226, 234, 243), (92, 106, 126)
BAR, PAPER, INK = (70, 96, 158), (255, 255, 255), (22, 24, 40)


def main(out):
    im = art.Image.new("RGB", (W * Q, H * Q), DESK)
    d = art.ImageDraw.Draw(im)

    def box(x0, y0, x1, y1, fill, up=True, w=2):
        d.rectangle((x0 * Q, y0 * Q, x1 * Q - 1, y1 * Q - 1), fill=fill)
        a, b = (LIGHT, DARK) if up else (DARK, LIGHT)
        for i in range(w):
            i += 0.5
            d.line(
                ((x0 + i) * Q, (y1 - i) * Q, (x0 + i) * Q, (y0 + i) * Q, (x1 - i) * Q, (y0 + i) * Q), fill=a, width=Q
            )
            d.line(
                ((x0 + i) * Q, (y1 - i) * Q, (x1 - i) * Q, (y1 - i) * Q, (x1 - i) * Q, (y0 + i) * Q), fill=b, width=Q
            )

    def text(x, y, s, px=13, spec="Lucida Grande", fill=INK, anchor="ls"):
        d.text((x * Q, y * Q), s, font=art.font(spec, px * Q), fill=fill, anchor=anchor)

    def rule(x0, x1, y, fill=INK):
        d.line((x0 * Q, y * Q, x1 * Q, y * Q), fill=fill, width=Q)

    # windows behind, cut off by the browser
    box(2, 2, 170, 54, FRAME)
    box(6, 14, 170, 52, PAPER, False)
    text(12, 28, "/export/home", 11)
    box(2, 54, 170, 236, FRAME)
    d.rectangle((6 * Q, 57 * Q, 170 * Q, 70 * Q), fill=BAR)
    text(10, 84, "File  Selected  View", 11)
    box(6, 90, 170, 116, PAPER, False)
    for i in range(3):
        x = 14 + 46 * i
        d.polygon(
            [(a * Q, b * Q) for a, b in ((x, 98), (x + 12, 98), (x + 15, 101), (x + 32, 101), (x + 32, 114), (x, 114))],
            fill=(236, 220, 150),
            outline=INK,
        )
    box(2, 118, 170, 462, FRAME)
    text(10, 134, "Terminal", 11)
    box(6, 140, 170, 438, PAPER, False)
    text(10, 156, "voyager%", 12, "Courier")
    text(10, 455, "Options", 11)

    # the browser
    x0, x1 = 152, 862
    box(x0, 2, x1, 766, FRAME, True, 3)
    d.rectangle(((x0 + 24) * Q, 5 * Q, (x1 - 24) * Q, 21 * Q), fill=BAR)
    box(x0 + 5, 5, x0 + 22, 21, FRAME)
    box(x1 - 22, 5, x1 - 5, 21, FRAME)
    text((x0 + x1) / 2, 18, "Welcome!", 13, "Lucida Grande:bold", PAPER, "ms")
    for i, s in enumerate(("File", "Edit", "View", "Places")):
        text(x0 + 14 + 44 * i, 41, s, 13)
    text(x1 - 14, 41, "Help", 13, anchor="rs")
    rule(x0 + 4, x1 - 4, 49, DARK)
    marks = (((8, -7), (-9, 0), (8, 7)), ((0, -8), (-9, 1), (-6, 1), (-6, 7), (6, 7), (6, 1), (9, 1)), ((-8, -7), (9, 0), (-8, 7)), ((-6, -7), (7, -2), (0, 1), (5, 7), (-6, 3)),
             ((-6, -6), (6, -6), (6, 6), (-6, 6)), ((0, -8), (8, 0), (0, 8), (-8, 0)), ((-7, -5), (7, -5), (0, 8)), ((-8, 5), (-8, -4), (8, -4), (8, 5)))  # fmt: skip
    for i, p in enumerate(marks):
        cx, cy = 344 + 46 * i, 78
        d.ellipse(((cx - 19) * Q, (cy - 13) * Q, (cx + 19) * Q, (cy + 13) * Q), fill=LIGHT, outline=INK, width=2 * Q)
        d.polygon([((cx + a * 0.8) * Q, (cy + b * 0.8) * Q) for a, b in p], fill=BAR)
    box(745, 66, 802, 92, FRAME, False)
    d.rectangle((812 * Q, 66 * Q, 846 * Q, 92 * Q), fill=(20, 26, 70))
    tile = sun_mark.brand(22 * Q, PAPER, part="diamond")
    im.paste(tile, (818 * Q, 68 * Q), tile)
    text(x0 + 14, 114, "Place:", 13)
    box(205, 99, 802, 122, PAPER, False)
    text(212, 115, "doc:/lib/hotjava/welcome.html", 13)
    d.rectangle(((x0 + 4) * Q, 146 * Q, (x1 - 4) * Q, 762 * Q), fill=PAPER)
    rule(x0 + 4, x1 - 4, 146, DARK)

    # its page: a triangle-headed figure at the left, headings at the right
    c = 314
    d.polygon(
        [
            (a * Q, b * Q)
            for a, b in ((c - 2, 182), (c + 14, 214), (c + 42, 250), (c, 238), (c - 40, 254), (c - 16, 216))
        ],
        fill=INK,
    )
    d.ellipse(((c - 21) * Q, 226 * Q, (c + 21) * Q, 268 * Q), fill=(196, 38, 62))
    d.ellipse(((c - 11) * Q, 232 * Q, (c - 3) * Q, 240 * Q), fill=(244, 190, 200))
    d.line(
        [(a * Q, b * Q) for a, b in ((c - 52, 270), (c - 60, 286), (c - 48, 300), (c - 22, 298), (c + 8, 290))],
        fill=INK,
        width=9 * Q,
        joint="curve",
    )
    d.ellipse(((c - 34) * Q, 278 * Q, (c + 16) * Q, 312 * Q), fill=INK)
    d.polygon(
        [(a * Q, b * Q) for a, b in ((c + 6, 276), (c + 46, 278), (c + 40, 326), (c + 14, 328))], fill=(38, 74, 190)
    )
    d.ellipse(((c + 6) * Q, 269 * Q, (c + 46) * Q, 285 * Q), fill=(120, 150, 232))
    d.arc(((c + 34) * Q, 286 * Q, (c + 58) * Q, 312 * Q), -80, 90, fill=(38, 74, 190), width=4 * Q)
    text(590, 232, "Welcome!", 24, "Lucida Grande:bold", INK, "ms")
    text(590, 284, "HotJava for Solaris", 17, "Lucida Grande:bold", INK, "ms")
    text(590, 304, "Version 1.0", 14, "Lucida Grande", DARK, "ms")
    rule(222, 790, 358)
    for i, s in enumerate(("Getting Started Using HotJava", "HotJava Feature List", "Configuring Proxies")):
        y = 398 + 39 * i
        text(506, y, s, 17, "Lucida Grande", (36, 48, 176), "ms")
        n = d.textlength(s, font=art.font("Lucida Grande", 17 * Q)) / Q / 2
        rule(506 - n, 506 + n, y + 3, (36, 48, 176))
    rule(222, 790, 496)
    logo = sun_mark.brand(50 * Q, (58, 60, 148))
    im.paste(logo, (392 * Q, 542 * Q), logo)
    for i in range(2):  # a steaming cup
        d.arc(
            ((566 + 12 * i) * Q, 518 * Q, (586 + 12 * i) * Q, 552 * Q),
            60 + 180 * i,
            240 + 180 * i,
            fill=(190, 60, 70),
            width=3 * Q,
        )
    d.chord((552 * Q, 536 * Q, 598 * Q, 584 * Q), 0, 180, fill=(58, 60, 148))
    d.arc((590 * Q, 560 * Q, 608 * Q, 576 * Q), -100, 100, fill=(58, 60, 148), width=3 * Q)
    d.ellipse((544 * Q, 584 * Q, 606 * Q, 592 * Q), fill=(58, 60, 148))
    text(575, 616, "JAVA", 20, "Times New Roman", (190, 60, 70), "ms")
    text(506, 642, "Copyright 1996, 1997 Sun Microsystems, Inc. All rights reserved.", 11, "Lucida Grande", DARK, "ms")

    # the icon at the bottom right
    d.polygon([(a * Q, b * Q) for a, b in ((982, 724), (1006, 724), (1003, 750), (985, 750))], fill=LIGHT, outline=INK)
    d.rectangle((978 * Q, 719 * Q, 1010 * Q, 724 * Q), fill=LIGHT, outline=INK)
    text(994, 763, "Trash", 11, "Lucida Grande", PAPER, "ms")
    im.resize((W, H), art.Image.LANCZOS).save(out, quality=88, method=6)


if __name__ == "__main__":
    main(sys.argv[1])
