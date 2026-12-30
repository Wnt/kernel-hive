"""Printed matter of the SIMATIC desk set: the KU-0316 legends and marks, the mouse's marks and the DVI plug faces.
Everything is drawn by the functions of the dc5800 set; only the atlases are smaller.
"""

import art
import ports

from machines.dc5800 import art as dc
from machines.dc5800 import kbd as dc5800_kbd
from machines.dc5800 import prints as desk


def dvid_pins():
    """Mating face of a DVI-D plug: white insert, three rows of eight pins and the flat blade (24+1)."""
    pins = [(-9.0 + 1.905 * i, 1.905 * (1 - j), 0.42) for j in range(3) for i in range(8)]
    return ports.face_art(23.0, 6.4, pins, [(9.4, 0, 4.0, 0.8, (176, 176, 168))], bg=(222, 222, 216))


def artwork(a):
    out = {}
    at = art.Atlas(512, 256, bg=(40, 40, 42, 255), pad=6)
    pic = dvid_pins()
    out["dvipins"] = (at.add(pic), pic.width / pic.height)
    out["swatch"] = {}
    for n, c in dc.SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/sset_plates.png")
    dc.tiles(a)

    dt = art.Atlas(1024, 1024, pad=6)
    prints = (("notice", desk.notice(), 0.72), ("hpkeys", desk.hpbox(14.6, 9.0, (24, 24, 26), (206, 206, 202), (24, 24, 26)), 1),
              ("lamps", desk.lamps(), 0.8), ("hpwhite", desk.roundel((222, 222, 220)), 0.8),
              ("optical", dc.word("Optical", 2.6, (150, 150, 152), "Futura:medium", 40), 0.7), ("grip", dc.grip(), 1))  # fmt: skip
    for n, pic, f in sorted(prints, key=lambda q: -q[1].height * q[2]):
        if f < 1:
            pic = pic.resize((round(pic.width * f), round(pic.height * f)), art.Image.LANCZOS)
        out[n] = (dt.add(pic), pic.width / pic.height)
    dt.im.save(f"{a}/sset_decals.png")

    out["keys"] = dc.key_atlas(dc5800_kbd.keys()[0], f"{a}/sset_keys.png")
    return out
