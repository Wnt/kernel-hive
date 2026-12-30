"""Display of the IBM PS/2 Model 80, a unit of its own so that another display can take its place: IBM 8514, 16 inch, for
1024 x 768, with its lead to the 8514/A card in slot 6 of the tower. The mains cord is left out.

Frame: that of the tower, as in set_ps2m80/model.py (origin on the floor under the tower's middle, front -Y, millimetres).
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import paint, place
from machines.ps2m80 import ps2m80_8514 as mon
from machines.ps2m80 import rear
from machines.table_ps2m80 import model as table
from machines.valuepoint import model as vp
from machines.valuepoint import art as print_art
from machines.valuepoint import live
from machines.deskproen.kit import cord
from machines.shared.ibm_live import gather
from machines.ps2m80.layout import AT as TOWER
from machines.set_ps2m80.model import plugged, seat, table_top

BADGE = (112, 116, 112)
MON_AT = (10.0, -74.0)  # on the table, from its middle


def art(a):
    """The art of the ValuePoint, with the badge toned down: in the photographs it hardly stands out from the grey."""
    from PIL import Image

    out = print_art.artwork(a)
    path = f"{a}/vp_plates.png"
    im = Image.open(path).convert("RGB")
    w, h = im.size
    u0, v0, u1, v1 = out["vp_mbadge"][0]
    box = (int(u0 * w), int((1 - v1) * h), int(u1 * w) + 1, int((1 - v0) * h) + 1)
    piece = im.crop(box)
    im.paste(Image.blend(piece, Image.new("RGB", piece.size, BADGE), 0.6), box[:2])
    im.save(path)
    return out


def lead(m, at):
    """From the back of the display over the rear edge of the table to the card in the tower."""
    h, edge = at.z + table.H, at.y + table.D / 2
    base = geo.Vector((at.x, at.y, h))
    parts, e = plugged(*vp.vga_plug(m), vp.port("vga", 0.0), geo.Vector(rear.CARD_PORT) + geo.Vector(TOWER))
    q = [geo.Vector(mon.exit_point(d)) + base + geo.Vector((*MON_AT, 0)) for d in (-2, 4, 14)]
    x = q[2].x
    return parts + [cord("video", [*q, (x - 2, edge + 30, h + 62), (x - 8, edge + 28, h - 20), (x - 20, edge + 24, h - 90), (x - 70, edge + 44, h - 230), (x - 200, edge + 74, h - 420), (x - 370, edge + 96, h - 556),
                                   (e.x + 80, e.y + 100, e.z - 46), (e.x + 14, e.y + 60, e.z - 20), (e.x, e.y + 18, e.z - 1), (e.x, e.y - 3, e.z)], 4.4, m["vcable"], 11, (2, 4, 7, 5, 6, 6, 7, 7, 7, 6, 5, 3))]  # fmt: skip


def build(a, arts):
    m = vp.materials(a)
    m["greige"] = pl.material("greige", "#6d6e69", 0.62, normal=0.4, grain=a)  # darker than on the 8513 in all photographs
    at = seat()
    mon_at = geo.Vector((at.x + MON_AT[0], at.y + MON_AT[1], at.z + table.H))
    parts, glass = mon.monitor(m, arts)
    cable = lead(m, at)
    for group in (parts, cable):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*parts, glass], mon_at)
    table_top(m, at)
    return {
        "groups": {"monitor": parts, "cables": cable}, "glass": glass,
        "controls": gather({"monitor": parts}, {"lamp_monitor": {"on": live.GREEN}}, {}),
        "ground": paint(m["pearl"]), "far": lambda: place(mon.far(m["pearl"]), mon_at), "noao": (), "far_size": 2048,
        "ao_size": {"monitor": (2048, 2048), "cables": (1024, 512)},
    }  # fmt: skip
