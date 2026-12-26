"""What works on the DL380 Gen9 set: the lamps that HP's user guide names, those of the monitor and the keyboard, and the drawer of the
slim DVD drive (docs/lab/HQ-LIVE-PARTS.md). Sources: dl380g9.sources.md, "Lamps and parts that open".

The disks stay in: only a technician pulls a carrier out. The drive's whole front, with lamp window and eject key, is the front of its
drawer, so the drawer itself is what one clicks. Lamps cannot travel: the lens stands on a light rod behind its window (ESTIMATE).
Server frame of dl380g9_kit; x of the carriers comes from dl380g9_front.
"""

import math

import geo

from machines.dl380g9_kit import F, block, paint, rect, sheet
from machines.h500_live import controls, tag

GREEN, BLUE, AMBER = "#7dea2c", "#3f8cff", "#ffa01e"
DISKS = 6
ON = {"on": GREEN, "amber": AMBER}
LAMPS = {
    "lamp_power": ON,
    "lamp_health_power": {"on": GREEN, "amber": AMBER, "red": "#ff3a22"},
    "lamp_net": GREEN,
    "lamp_uid": BLUE,
    "lamp_cd": GREEN,
    "lamp_supply": GREEN,
    "lamp_monitor": "#f2f4ff",
    **{f"lamp_{n}": GREEN for n in ("num", "caps", "scroll", "ilo_link", "ilo_active")},
    **{f"lamp_disk_{i}_power": ON for i in range(DISKS)},
    **{f"lamp_hd_{i}": GREEN for i in range(DISKS)},
    **{f"lamp_nic_{n}_{i}": GREEN for n in ("link", "active") for i in range(4)},
}
PARTS = {"tray_cd": {"name": "DVD drive drawer", "open": {"move": (0, -130, 0), "time": 1.2}}}


def band(name, x, z, y, shapes, mat):
    """Flat curved bars on the front plane: each (centre u, v, radius, from, to in degrees, width, steps), v up."""
    bm = geo.bmesh.new()
    for u, v, r, a, b, w, n in shapes:
        rows = []
        for i in range(n + 1):
            q = math.radians(a + (b - a) * i / n)
            rows.append(
                [bm.verts.new((x + u + s * math.cos(q), y, z + v + s * math.sin(q))) for s in (r - w / 2, r + w / 2)]
            )
        for (p0, p1), (q0, q1) in zip(rows, rows[1:], strict=False):
            f = bm.faces.new((p0, p1, q1, q0))
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def disk_lamps(m, arts, i, x, z, y):
    """The green sign for a disk in service, three short bars, and the four sectors of the activity ring round it."""
    sign = [(0.05 + 1.05 * k, 0.0, 1.13, 140, 220, 0.5, 4) for k in range(3)]
    ring = [(0.0, 0.0, 3.4, 90 * k + 7, 90 * k + 83, 0.95, 5) for k in range(4)]
    out = tag(f"lamp_disk_{i}_power", paint(band("dsign", x, z, y, sign, m["print"]), m, arts, "signoff"))
    return out + tag(f"lamp_hd_{i}", paint(band("dring", x, z, y, ring, m["print"]), m, arts, "ringoff"))


# --- the DVD drive ----------------------------------------------------------------------------------------

BEZEL = (-212.7, -80.9, 66.1, 77.5)
WINDOW = (-142.8, -138.8, 69.6, 72.3)
MID, TOP, LONG = -150.3, 74.6, 133.0  # the disc lies a little to the left of the middle, clear of the rod


def drawer(m, arts, y):
    """(what slides out, what stays) of the drive whose front is at depth y."""
    k = m["black"]
    x0, x1, z0, z1 = WINDOW
    key = rect(-132.2, -122.3, 68.9, 73.6, 0.5)
    hole = [(-111.6 + 0.7 * math.cos(q * math.pi / 4), 70.2 + 0.7 * math.sin(q * math.pi / 4)) for q in range(8)]
    moving = [
        sheet("dvd", rect(*BEZEL), [key, rect(x0, x1, z0, z1), hole], y, y + 4, k, back=True),
        block("eject", -131.8, -122.7, y - 0.5, y + 3.8, 69.3, 73.2, k, 0.4),
        block("pinhole", -112.5, -110.7, y + 2.8, y + 3.8, 69.3, 71.1, m["dark"]),
    ]
    cy = y + 66.5
    body = block("fill_drawer", -211.2, -82.4, y + 3.9, y + LONG, 66.9, TOP, k)
    geo.cut(body, [geo.cylinder("s", 60.5, TOP - 1.9, TOP + 3, "z", None, (MID, cy), 48)], k)
    slot = [(MID + 9.2 * math.cos(q), cy + 9.2 * math.sin(q)) for q in (math.pi * i / 10 for i in range(10, 21))]
    slot = [(max(min(a, MID + 6.8), MID - 9.2), b) for a, b in slot] + [(MID + 6.8, cy + 46), (MID - 9.2, cy + 46)]
    geo.cut(body, [geo.prism("s", slot, "z", 68.0, TOP + 1, None)], m["dark"])
    geo.cut(body, [block("s", x0, x1, y, y + LONG + 3, z0 - 0.1, z1 + 0.1, None)], m["dark"])
    moving += [
        body,
        geo.cylinder("fill_hub", 6.6, 67.9, TOP + 0.9, "z", m["steel"], (MID, cy), 24, 0.7),
        block("fill_laser", MID - 8.2, MID + 5.6, cy + 16, cy + 31, 67.9, 71.6, m["steel"], 0.4),
        geo.cylinder("fill_eye", 2.4, 71.4, 72.2, "z", m["dark"], (MID - 1.2, cy + 24), 14),
    ]
    well = block("fill_well", -214.2, -79.4, y + 1.4, y + LONG + 6, 65.05, 78.9, m["dark"])
    geo.cut(well, [block("s", -212.95, -80.65, y, y + LONG + 4, 65.85, 77.75, None)], m["dark"])
    rod = block("fill_rod", x0 + 0.7, x1 - 0.7, y + 2.9, y + LONG + 4.5, z0 + 0.5, z1 - 0.5, m["matt"])
    lens = paint(block("lamp", x0 + 0.1, x1 - 0.1, y + 0.2, y + 3, z0 + 0.1, z1 - 0.1, None), m, arts, "off")
    return tag("tray_cd", *moving), [well, rod, *tag("lamp_cd", lens)]


def behind(m):
    """The dark sheet behind the front, with room for the drive."""
    return [
        block("fill_front", -214, -79.0, F + 34, F + 35, 3, 65.0, m["dark"]),
        block("fill_front", -79.0, 58, F + 34, F + 35, 3, 84, m["dark"]),
    ]


__all__ = ["DISKS", "LAMPS", "PARTS", "behind", "controls", "disk_lamps", "drawer", "tag"]
