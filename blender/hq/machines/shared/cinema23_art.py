"""Artwork of the 23-inch Apple Cinema HD Display (ADC) and its DVI to ADC Adapter, for any machine that shows them.

`glass(a, outline)` writes `cinema23_glass.png`, the drawn acrylic in millimetre fields; `prints(solid, decal)` hands the other
pictures to the machine's own atlases; `SWATCH` goes into its plain colours. All drawn; labels carry no serial number.
"""

import apple_art
import art

from machines.g4 import art as ga
from machines.g4cube import art as ca
from machines.g4cube import glass as gl
from machines.g4cube.glass import DARK, LIGHT, line

FRAME = (614.0, 490.0)  # field of the front frame, from the desk up
SHELL = (614.0, 424.0)  # field of the rear shell
LEG = (107.0, 184.0)
TONES = {"edge": (LIGHT, 0.6), "soft": (LIGHT, 0.2), "thin": (LIGHT, 0.05), "dim": (DARK, 0.2)}

SWATCH = {
    "c_white": "#e7e8e6", "c_line": "#b9bcbb", "c_case": "#c0c6cb", "c_lip": "#dfe2e3", "c_hinge": "#c3c8cc", "c_well": "#4a5056", "c_mask": "#101113",
    "c_metal": "#c4c8ca", "c_dark": "#17191c", "c_cord": "#dcddd8", "c_mark": "#8f979e", "c_gold": "#b99a55",
}  # fmt: skip


def shell():
    """The clear rear shell seen flat: nearly nothing, a soft window mirrored in it, brighter where it turns to the rim."""
    import numpy as np

    w, h = SHELL
    s = gl.Sheet(w, h, 2.0, (LIGHT, 0.03))
    x, y = s.x - w / 2, s.y - h / 2
    q = np.maximum(abs(x) - (w / 2 - 30), abs(y) - (h / 2 - 30))
    d = 30 - q  # from the rim inwards, corners aside
    g = (x * 0.45 + y) / 120
    s.lay(LIGHT, 0.10 * np.exp(-((g - 0.9) ** 2) * 6) + 0.05 * np.exp(-((g + 0.7) ** 2) * 16))
    s.lay(LIGHT, 0.30 * line(d, 2.0, 2.4, 1.4))
    s.lay(DARK, 0.16 * line(d, 7.0, 3.0, 3.0))
    s.lay(LIGHT, 0.16 * line(d, 14.0, 3.0, 4.0))
    return s.picture()


def leg():
    """Rear foot with its stadium opening."""
    import numpy as np

    w, h = LEG
    s = gl.outlined(w, h, 4.0, [(1, 0), (w - 1, 0), (w - 1, h), (1, h)])
    q = np.hypot(s.x - w / 2, s.y - np.clip(s.y, 88 - 44, 88 + 44)) - 13
    s.lay(DARK, 0.3 * line(q, 3.4, 2.4, 1.0))
    s.lay(LIGHT, 0.8 * line(q, 0.8, 1.2, 0.5))
    return s.picture()


def glass(a, outline):
    at = art.Atlas(1900, 2440, bg=(*LIGHT, 0), pad=6)
    w, h = FRAME
    out = {"frame": at.add(gl.outlined(w, h, 3.0, [(x + w / 2, v) for x, v in outline]).picture())}
    out["shell"] = at.add(shell().resize((1228, 848)))
    out["leg"] = at.add(leg())
    for n, (c, alpha) in TONES.items():
        r = at.add(art.Image.new("RGBA", (24, 24), (*c, round(alpha * 255))))
        out[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    print("[art] acrylic filled to", at.y + at.shelf, "of", at.im.height)
    at.im.save(f"{a}/cinema23_glass.png")
    return out


def label(k=12):
    """Underside of the adapter as in the photo: apple, name, approvals. The number strip stays blank."""
    w, h = 102, 96
    ink = (150, 153, 156)
    im = art.Image.new("RGB", (w * k, h * k), (236, 237, 235))
    d = art.ImageDraw.Draw(im)

    def mid(p, y, wide):
        p = p.resize((round(wide * k), round(p.height * wide * k / p.width)), art.Image.LANCZOS)
        im.paste(p, (round(w * k / 2 - p.width / 2), round(y * k)), p)

    n = 8 * k
    im.paste(art.Image.new("RGB", (n, n), ink), (w * k // 2 - n // 2, 18 * k), apple_art.apple_mask(n))
    mid(art.text("DVI to ADC Adapter", "Lato", 60, ink, 0), 30, 38)
    mid(art.text("Designed by Apple in California   Model No. A1006", "Lato", 40, ink, 0), 37, 52)
    x = 28 * k
    for i in range(5):  # approval marks, too small to read in the photo: rings only
        d.ellipse((x, 58 * k, x + 5 * k, 63 * k), outline=ink, width=k // 3)
        x += 10 * k
    d.rounded_rectangle((66 * k, 86 * k, 96 * k, 90 * k), k, outline=ink, width=k // 5)
    return im


def adc():
    """Face of the ADC socket: white insulator, three rows of ten and the cross of the analogue pins."""
    k = 24
    im = art.Image.new("RGB", (25 * k, 8 * k), (226, 227, 223))
    d = art.ImageDraw.Draw(im)
    for j in range(3):
        for i in range(10):
            x, y = (2.2 + 1.62 * i) * k, (2.2 + 1.8 * j) * k
            d.rectangle((x - 0.42 * k, y - 0.42 * k, x + 0.42 * k, y + 0.42 * k), fill=(58, 58, 60))
    cx, cy = 21.0 * k, 4.0 * k
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.rectangle(
                (
                    cx + sx * 1.0 * k - 0.5 * k,
                    cy + sy * 1.0 * k - 0.5 * k,
                    cx + sx * 1.0 * k + 0.5 * k,
                    cy + sy * 1.0 * k + 0.5 * k,
                ),
                fill=(58, 58, 60),
            )
    return im


def prints(solid, decal):
    grey, hole = (196, 200, 202), (30, 33, 36)
    solid("c_vent", ca.dots(228, 21, 5.0, 1.75, grey, hole, 7))
    solid("c_label", label())
    solid("c_adc", adc())
    decal("c_applerear", ca.tinted_apple(520, (52, 66, 92), (66, 84, 112), 30))
    decal("c_apple", ca.tinted_apple(260, (40, 44, 50), (48, 54, 60), 0))
    decal("c_appletop", ca.tinted_apple(260, (206, 208, 206), (206, 208, 206), 0))
    decal("c_sun", ca.sun())
    decal("c_usb", ga.usb(96, (120, 124, 128)))
