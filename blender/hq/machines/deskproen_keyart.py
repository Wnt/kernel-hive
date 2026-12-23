"""Printed matter of the Compaq keyboard: lamp field, warning text and the signs on the keys. All places and sizes were
read off a photo squared up on the key plane (deskproen.sources.md, keyboard); nothing is cut out of a photo.
"""

from machines.deskproen_art import BLACK, RED, SANS, Pad, logo_mask, tinted

PANEL = (76.5, 20.0)
WARN = (57.0, 13.0)


def panel():
    """Lamp field with a line across: the red maker's name above it, three lamps with their signs below."""
    w, h = PANEL
    p = Pad(w, h, 15)
    p.box(0.1, 0.1, w - 0.2, h - 0.2, 1.4, (224, 225, 223, 255), (164, 163, 158, 255), 0.22)
    p.line([(0.3, 9.9), (w - 0.3, 9.9)], 0.24, (168, 167, 163, 255))
    p.paste(tinted(logo_mask(700), RED), 34.3, 2.9, 32.4)
    for x in (9.6, 33.5, 57.4):
        p.box(x - 2.0, 14.0, 4.0, 1.5, 0.75, (112, 112, 110, 255), (146, 145, 141, 255), 0.18)
    for s, x in (("1", 14.0), ("A", 38.6)):
        p.text(s, x, 16.1, 2.7, SANS, (84, 85, 88, 255), "ms")
    ink = (84, 85, 88, 255)
    p.line([(62.4, 13.2), (62.4, 15.2)], 0.3, ink)
    p.poly([(61.4, 14.5), (63.4, 14.5), (62.4, 15.7)], ink)
    p.line([(61.2, 16.2), (63.6, 16.2)], 0.3, ink)
    return p.done()


def warning():
    w, h = WARN
    p = Pad(w, h, 15)
    p.line([(17.6, 3.6), (19.5, 0.6), (21.4, 3.6), (17.6, 3.6), (18.0, 3.0)], 0.28, BLACK)
    p.line([(19.5, 1.5), (19.5, 2.6)], 0.3, BLACK)
    p.oval(19.5, 3.1, 0.17, fill=BLACK)
    p.text("WARNING", 31.2, 3.6, 2.5, SANS, BLACK, "ms", 18.7)
    p.line([(0.5, 4.8), (w - 0.5, 4.8)], 0.25, BLACK)
    for i, (s, long) in enumerate((("To reduce risk of serious injury to hands,", 44), ("wrists or other joints,", 23), ("read Safety & Comfort Guide.", 32))):
        p.text(s, w / 2, 7.2 + i * 2.35, 1.6, SANS, BLACK, "ms", long)
    return p.done()


# signs for keyboard.legends: (draw, x, y, s, ink), all in dots; s is the length of the sign


def pointer(way):
    """Long thin arrow with a small solid head."""
    dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]

    def draw(d, x, y, s, ink):
        x0, y0 = (x if dx >= 0 else x + s), (y if dy >= 0 else y + s)
        x1, y1 = x0 + dx * s, y0 + dy * s
        hx, hy, k = x1 - dx * s * 0.36, y1 - dy * s * 0.36, s * 0.13
        d.line((x0, y0, hx, hy), fill=ink, width=max(1, round(s * 0.055)))
        d.polygon([(x1, y1), (hx - dy * k, hy + dx * k), (hx + dy * k, hy - dx * k)], fill=ink)

    return draw


def tab(d, x, y, s, ink):
    """Arrow to the left stop above, arrow to the right stop below."""
    w, low = max(1, round(s * 0.055)), y + s * 1.05
    pointer("l")(d, x, y, s, ink)
    pointer("r")(d, x, low, s, ink)
    d.line((x, y - s * 0.16, x, y + s * 0.16), fill=ink, width=w)
    d.line((x + s, low - s * 0.16, x + s, low + s * 0.16), fill=ink, width=w)


def enter(d, x, y, s, ink):
    pointer("l")(d, x, y, s, ink)
    d.line((x + s, y, x + s, y - s * 0.26), fill=ink, width=max(1, round(s * 0.055)))


def rule(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=max(1, round(s * 0.035)))


def bump(d, x, y, s, ink):
    """Raised bar that marks F and J, seen as a faint line."""
    d.line((x, y, x + s, y), fill=(172, 172, 168), width=max(1, round(s * 0.09)))


def windows(d, x, y, s, ink):
    """The Windows flag in outline, with its trail of squares."""
    w = max(1, round(s * 0.045))
    for i in range(3):
        for j in range(4):
            a, b = x + i * s * 0.12, y + s * (0.08 + j * 0.16 + 0.03 * (2 - i))
            d.rectangle((a, b, a + s * 0.07, b + s * 0.07), fill=ink)
    x0, x1, y0, y1 = x + s * 0.38, x + s, y, y + s * 0.68
    d.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], fill=ink, width=w)
    d.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=ink, width=w)
    d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=ink, width=w)


def menu(d, x, y, s, ink):
    """List with a pointer at its lower right corner."""
    w = max(1, round(s * 0.05))
    d.rectangle((x, y, x + s * 0.62, y + s * 0.8), outline=ink, width=w)
    for i in range(4):
        d.line((x + s * 0.12, y + s * (0.16 + i * 0.16), x + s * 0.5, y + s * (0.16 + i * 0.16)), fill=ink, width=w)
    d.polygon([(x + s * 0.62, y + s * 0.3), (x + s * 0.62, y + s * 0.92), (x + s * 0.76, y + s * 0.78), (x + s, y + s * 0.78)], fill=ink)


def shift(d, x, y, s, ink):
    q = [(0.35, 0), (0.7, 0.42), (0.52, 0.42), (0.52, 1), (0.18, 1), (0.18, 0.42), (0, 0.42)]
    d.line([(x + a * s, y + b * s) for a, b in [*q, q[0], q[1]]], fill=ink, width=max(1, round(s * 0.07)))
