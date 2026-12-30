"""Artwork of the CM-5, all drawn here: the sheet of a lamp board with its holes, and plain colours, fan and breaker of the power bay."""

import art
from art import Image, ImageDraw
from machines.cm5 import layout as lay

FLAT = {
    "cm_zinc": ("#a9aaa6", 0.42, 0.6), "cm_black": ("#17171a", 0.55, 0.0), "cm_box": ("#8f918f", 0.45, 0.5), "cm_dark": ("#26272a", 0.6, 0.1),
    "cm_tan": ("#b59a58", 0.6, 0.0), "cm_board": ("#262f2b", 0.55, 0.0), "cm_brown": ("#5b3627", 0.5, 0.0), "cm_foam": ("#3a3733", 0.95, 0.0),
    "cm_red": ("#a8261e", 0.45, 0.0), "cm_white": ("#d6d4ca", 0.55, 0.0), "cm_copper": ("#a8683c", 0.35, 0.8), "cm_gold": ("#b8964e", 0.35, 0.7),
}  # fmt: skip


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def board(k=4, ss=2):
    """One board of 32 rows, k pixels a millimetre. The holes are clear: the lamps stand behind them."""
    from PIL import ImageChops  # not in Blender, which imports this file too

    q = k * ss
    y0, y1 = lay.BOARD_Y
    w, h = (y1 - y0) * q, lay.BOARD_H * q
    im = Image.new("RGBA", (round(w), round(h)), (24, 24, 25, 255))
    d = ImageDraw.Draw(im)
    left, right = lay.GRID_Y - 3 - y0, lay.lamp_at(0, 0, 15)[0] + lay.PITCH_Y / 2 + 3 - y0
    d.rectangle((left * q, 0, right * q, h), fill=(10, 10, 11, 255))
    for x in (4, 12):  # edges of the frame that carries the boards
        d.line((x * q, 0, x * q, h), fill=(56, 56, 57, 255), width=q // 2)
    d.line((w - 6 * q, 0, w - 6 * q, h), fill=(60, 60, 61, 255), width=q // 2)
    lw, lh = lay.LENS
    ink = (84, 84, 85, 255)
    holes, glow = (Image.new("L", im.size, 0) for _ in range(2))
    dh, dg = ImageDraw.Draw(holes), ImageDraw.Draw(glow)
    for r in range(lay.ROWS):
        z = lay.BOARD_H - (lay.lamp_at(0, r, 0)[1] - lay.GRID_Z)
        for g in range(2):
            a = lay.lamp_at(0, 0, g * 8)[0] - lay.PITCH_Y / 2 - y0
            b = lay.lamp_at(0, 0, g * 8 + 7)[0] + lay.PITCH_Y / 2 - y0
            d.rounded_rectangle(
                (a * q, (z - 3.9) * q, b * q, (z + 3.9) * q),
                q,
                outline=ink,
                width=max(1, round(0.45 * q)),
                fill=(14, 14, 15, 255),
            )
        for c in range(lay.COLS):
            y = lay.lamp_at(0, r, c)[0] - y0
            for e, pen, v in ((1.3, dg, 70), (0.9, dg, 110), (0.45, dg, 165), (0, dh, 255)):
                p, t = lw / 2 + e, lh / 2 + e
                pen.rounded_rectangle(((y - p) * q, (z - t) * q, (y + p) * q, (z + t) * q), t * q, fill=v)
    im.putalpha(ImageChops.invert(ImageChops.lighter(holes, glow)))
    d.rectangle((0, 0, w, 1.6 * q), fill=(128, 112, 78, 255))  # tan strip in the joint
    return im.resize((round(w / ss), round(h / ss)), Image.LANCZOS)


def fan(k=1.6):
    """Fan of a power supply behind its wire guard, 108 mm."""
    s = round(108 * k * 2)
    im = Image.new("RGB", (s, s), rgb("#26272a"))
    d = ImageDraw.Draw(im)
    c = s / 2
    d.ellipse((s * 0.04, s * 0.04, s * 0.96, s * 0.96), fill=(9, 9, 10))
    for a in range(0, 360, 51):
        d.pieslice((s * 0.09, s * 0.09, s * 0.91, s * 0.91), a, a + 30, fill=(30, 30, 33))
    for f in (0.44, 0.35, 0.26):
        d.ellipse((c - f * s, c - f * s, c + f * s, c + f * s), outline=(150, 151, 150), width=round(1.6 * k * 2))
    d.ellipse(
        (c - 0.17 * s, c - 0.17 * s, c + 0.17 * s, c + 0.17 * s),
        fill=(20, 20, 22),
        outline=(150, 151, 150),
        width=round(1.6 * k * 2),
    )
    d.line((c, s * 0.06, c, s * 0.94), fill=(150, 151, 150), width=round(1.6 * k * 2))
    d.line((s * 0.06, c, s * 0.94, c), fill=(150, 151, 150), width=round(1.6 * k * 2))
    return im.resize((s // 2, s // 2), Image.LANCZOS)


def sheet(a, name, flat, pics, size):
    """An atlas of plain colours and pictures with its roughness and metalness; returns {"flat": uv, "xt": rects}."""
    colour, shine = (art.Atlas(*size, (30, 30, 32, 255)) for _ in range(2))
    out = {"flat": {}, "xt": {}}
    for n, (c, rough, metal) in flat.items():
        r = colour.add(Image.new("RGBA", (20, 20), (*rgb(c), 255)))
        shine.add(Image.new("RGBA", (20, 20), (255, round(rough * 255), round(metal * 255), 255)))
        out["flat"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    for n, im in pics.items():
        out["xt"][n] = colour.add(im.convert("RGBA"))
        shine.add(Image.new("RGBA", im.size, (255, 140, 0, 255)))
    colour.im.convert("RGB").save(f"{a}/{name}.png")
    shine.im.convert("RGB").save(f"{a}/{name}_shine.png")
    return out


def artwork(a):
    mask = art.Atlas(1024, 1400, (24, 24, 25, 255), 6)
    rects = {"board": mask.add(board()), "pane": mask.add(Image.new("RGBA", (64, 64), (6, 6, 8, 46)))}
    u0, v0, u1, v1 = rects[
        "pane"
    ]  # its middle only, so that the border does not bleed in when the picture is scaled down
    du, dv = (u1 - u0) / 3, (v1 - v0) / 3
    rects["pane"] = (u0 + du, v0 + dv, u1 - du, v1 - dv)
    mask.im.save(f"{a}/cm5_mask.png")
    return {"mask": rects, "print": sheet(a, "cm5_print", FLAT, {"fan": fan()}, (512, 256))}
