"""Small labels under the NeXT keyboard and mouse, and the screws there. Wording: E/13 and E/15 of sources.md."""

import art

from machines.next import art as next_art


def frame(d, k, w, h, r):
    """Edge of a sunk label field."""
    d.rounded_rectangle([0.15 * k, 0.15 * k, (w - 0.15) * k, (h - 0.15) * k], r * k, outline=(8, 8, 9, 255), width=max(2, round(0.3 * k)))


def boxed_k(d, k, x, y, s):
    d.rectangle([v * k for v in (x, y, x + s, y + s)], outline=next_art.W4, width=max(1, round(0.09 * s * k)))
    next_art.write(d, k, x + s / 2, y + 0.82 * s, 0.9 * s, "K", anchor="ms")


def mouse_label(k=16):
    """Under the mouse, 52 x 19 mm; the serial strip stays empty."""
    im, d = next_art.clear(52, 19, k)
    frame(d, k, 52, 19, 1.4)
    cube = next_art.cube_white(round(7 * k))
    im.paste(cube, (round(1.8 * k), round(1.2 * k)), cube)
    d.rectangle([v * k for v in (10, 1.7, 49.4, 8.2)], fill=next_art.W4)
    next_art.write(d, k, 9.8, 10.1, 1.75, "NeXT, Inc. Redwood City, CA")
    next_art.write(d, k, 49.4, 10.1, 1.75, "Made in Japan", anchor="rs")
    next_art.block(d, k, 9.8, 12.9, 1.65, ("Listed Accessory for use", "with NeXT Monitor,", "model N4000A", "Part 193"), next_art.H, 1.03)
    boxed_k(d, k, 28.8, 15.7, 2.3)
    next_art.ul(d, k, 36.4, 14.2, 3.4)
    next_art.csa(d, k, 45, 14.0, 3.0)
    next_art.write(d, k, 45.6, 18.2, 1.55, "LR93621", anchor="ms")
    return im


def keyboard_label(k=16):
    """Under the keyboard, 42 mm square; the serial strip stays empty."""
    im, d = next_art.clear(42, 41, k)
    frame(d, k, 42, 41, 2)
    cube = next_art.cube_white(round(8 * k), "™")
    im.paste(cube, (round(2.4 * k), round(1.8 * k)), cube)
    next_art.block(d, k, 21.8, 4.5, 1.95, ("NeXT Computer, Inc.", "Redwood City, CA", "Made in Japan", "EDP EQUIPMENT"), next_art.H, 1.1)
    d.rectangle([v * k for v in (2.6, 14.4, 40.4, 22.8)], fill=next_art.W4)
    next_art.ul(d, k, 6, 29.6, 3.6)
    next_art.csa(d, k, 14.6, 29.4, 3.4)
    next_art.block(d, k, 21.2, 27, 1.7, ("Listed accessory for use", "with NeXT™ monitor,", "model N4000A and", "NeXT Sound Box", "model N4004"), next_art.H, 1.12)
    next_art.write(d, k, 6, 35.9, 1.9, "33Z4", anchor="ms")
    next_art.write(d, k, 14.8, 35.9, 1.9, "LR93619", anchor="ms")
    next_art.write(d, k, 2.2, 39.9, 1.9, "Part 2231")
    boxed_k(d, k, 13.4, 37.4, 2.7)
    return im


def sunk_screw():
    """Small cross-head screw at the bottom of its hole."""
    im = art.Image.new("RGBA", (192, 192), (6, 6, 7, 0))
    d = art.ImageDraw.Draw(im)
    for r, c in ((94, (4, 4, 5)), (74, (74, 76, 80)), (64, (46, 47, 50))):
        d.ellipse((96 - r, 96 - r, 96 + r, 96 + r), fill=(*c, 255))
    d.rectangle((86, 50, 106, 142), fill=(4, 4, 5, 255))
    d.rectangle((50, 86, 142, 106), fill=(4, 4, 5, 255))
    return next_art.shrink(im, 2)
