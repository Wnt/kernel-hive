"""The punched steel of the H500 as see-through pictures: top vent, side vent, exhaust grille, slot covers. Runs in the art stage."""

import math

import art


def holes(w, h, k, sheet, spots, slots=()):
    """A sheet w x h mm with round holes [(x, y, r)] and long holes [(x0, y0, x1, y1, r)] cut out of it."""
    s = 4
    a = art.Image.new("L", (round(w * k * s), round(h * k * s)), 255)
    d = art.ImageDraw.Draw(a)
    q = k * s
    for x, y, r in spots:
        d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=0)
    for x0, y0, x1, y1, r in slots:
        d.line((x0 * q, y0 * q, x1 * q, y1 * q), fill=0, width=round(2 * r * q))
        for x, y in ((x0, y0), (x1, y1)):
            d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=0)
    a = a.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", a.size, (*sheet, 255))
    out.putalpha(a)
    return out


TOP_P, TOP_N = 4.27, 16  # top vent: pitch, holes each side of the middle one (33 x 33)
TOP_HALF = TOP_P * (TOP_N + 0.5)
SIDE_P, SIDE_ROWS = 4.03, 17  # side vent: 8 x 102 holes in six equal patches
GRID_P = 5.97  # rear grille: hole pitch
GRID_HALF = 57.0


def top_quarter(sheet):
    """Quarter of the top vent, its inner corner (the middle of the vent) at the bottom right. Holes shrink towards the first
    and last columns only (along the depth), and a slot for the fan's screw runs outwards at 45 degrees."""
    r = {16: 0.55, 15: 0.85, 14: 1.12, 13: 1.32}
    slot = (TOP_HALF - 52.2 - 11.0, TOP_HALF - 52.2 - 11.0, TOP_HALF - 52.2, TOP_HALF - 52.2, 1.9)
    spots = []
    for i in range(TOP_N + 1):
        for j in range(TOP_N + 1):
            x, y = TOP_HALF - i * TOP_P, TOP_HALF - j * TOP_P
            t = min(1, max(0, ((x - slot[0]) + (y - slot[1])) / 22.0))
            if math.hypot(x - slot[0] - 11 * t, y - slot[1] - 11 * t) < 3.9:
                continue
            spots.append((x, y, r.get(i, 1.46)))
    return holes(TOP_HALF, TOP_HALF, 14, sheet, spots, [slot, (slot[2], slot[3], slot[2] + 0.01, slot[3], 2.9)])


def side_patch(sheet):
    w, h = 8 * SIDE_P, SIDE_ROWS * SIDE_P
    return holes(
        w, h, 14, sheet, [((i + 0.5) * SIDE_P, (j + 0.5) * SIDE_P, 1.36) for i in range(8) for j in range(SIDE_ROWS)]
    )


def rear_quarter(sheet):
    """Quarter of the exhaust grille: round holes in a close-packed field, corner cut out for the screw."""
    spots = []
    for i in range(11):
        for j in range(11):
            x, y = i * GRID_P * 0.866, (j + (0.5 if i % 2 else 0)) * GRID_P
            if y < (38 if i > 8 else 55):
                spots.append((GRID_HALF - x, GRID_HALF - y, 2.5))
    return holes(GRID_HALF, GRID_HALF, 14, sheet, spots)


def slot_cover(sheet):
    """Perforated middle of a slot cover, 90 x 12.6 mm: the field of holes is cut off by an oval with round ends."""
    spots = [
        (45 + (i + (0.5 if j % 2 else 0)) * 3.7, 6.3 + j * 3.2, 1.55) for j in range(-2, 3) for i in range(-13, 14)
    ]
    im = holes(90, 12.6, 14, sheet, spots)
    oval = art.Image.new("L", (im.width * 2, im.height * 2), 255)
    art.ImageDraw.Draw(oval).rounded_rectangle((3, 3, oval.width - 4, oval.height - 4), oval.height / 2 - 4, fill=0)
    im.paste((*sheet, 255), (0, 0), oval.resize(im.size, art.Image.LANCZOS))
    return im
