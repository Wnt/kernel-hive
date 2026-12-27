"""Dell Dimension 8100: connectors at the rear, the six card slots and the fans' stand-ins. Same frame as dim8100_case.
Everything looks to +Y; x is still the front view's, so larger x lies to the left when seen from behind."""

import math

import geo
import pipeline as pl
import ports
from parts import mark, wide

from machines import dim8100_art as art
from machines import dim8100_case as case
from machines import dim8100_live as live

IO_Y = case.PLATE - 4.5  # face of the coloured sheet
SHEET = (-1, 0, 0), (0, 0, 1)  # right and up of a print seen from the rear


def upright(obs, x, z, turn=90):
    return [geo.move(o, (0, 0, 0), (0, turn, 0), (x, 0, z)) for o in obs]


def insert(m, x, z, y, r=2.5, ln=2.4):
    """Round threaded insert beside a D-sub: rolled rim, dark thread."""
    c = ports.circle
    return [ports.turned("insert", [(c(r, 12), y - 0.3), (c(r, 12), y + ln - 0.7), (c(r - 0.6, 12), y + ln), (c(1.45, 12), y + ln), (c(1.3, 12), y + 0.5)], m["steel"], x, z), ports.plate("bore", c(1.35, 12), x, z, y + 0.6, m["black"])]


def ears(m, x, z, y, screws):
    """Rounded metal flange behind the shell with an insert at each end."""
    out = [geo.prism("ears", geo.rrect(screws + 8.6, 8.6, 4.0, 4, x, z), "y", y - 0.3, y + 0.8, m["steel"], 0.3, 1)]
    for s in (-1, 1):
        out += insert(m, x + s * screws / 2, z, y + 0.8)
    return out


def ps2(m, arts, x, z, y, name):
    """Mini-DIN with its wide funnel of a metal ring."""
    c = ports.circle
    ring = [(c(7.1, 24), y - 1), (c(7.1, 24), y + 1.4), (c(6.5, 24), y + 1.9), (c(5.5, 24), y + 1.5), (c(4.7, 24), y - 0.4)]
    return [ports.turned("mdring", ring, m["steel"], x, z), ports.plate("mdface", c(4.7, 24), x, z, y - 0.7, m["print"], arts[name][0], (9.6, 9.6))]


def audio(m, x, z, y, mat):
    """3.5 mm jack: coloured collar round a dark hole."""
    c = ports.circle
    s = [(c(3.2, 20), y), (c(3.2, 20), y + 1.6), (c(2.8, 20), y + 2.0), (c(1.9, 20), y + 2.0), (c(1.75, 20), y + 0.3)]
    return [ports.turned("ajack", s, m[mat], x, z), ports.plate("ahole", c(1.85, 20), x, z, y + 0.4, m["void"])]


def usb_pair(m, x, z):
    """Two upright USB sockets side by side, 15.6 x 15 mm."""
    y, out = IO_Y, []
    for s in (-1, 1):
        cx = x + s * 4.05
        shell = geo.box("usb", (6.6, 9, 14.4), (cx, y - 1.0, z - 7.2), m["steel"], 0.4, 1)
        geo.cut(shell, [geo.box("s", (5.4, 9, 13.2), (cx, y + 1.0, z - 6.6), None, 0)], m["black"])
        out += [shell, geo.box("tongue", (1.9, 6.6, 11.0), (cx + 1.0, y - 0.6, z - 5.5), m["dark"], 0.2, 1)]
    return out


def printed(ob, rect, area):
    """Map a print over the box `area` (left x, right x, bottom, top as seen from the rear)."""
    x0, x1, z0, z1 = area
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (rect[0] + (rect[2] - rect[0]) * (x0 - c.x) / (x0 - x1), rect[1] + (rect[3] - rect[1]) * (c.z - z0) / (z1 - z0))
    return ob


def io(m, arts):
    """The board's connectors in their colour-coded sheet."""
    x0, x1, z1, z0 = art.IO
    y = IO_Y
    w, h, cx = x0 - x1, z1 - z0, (x0 + x1) / 2
    back = geo.box("ioback", (44, 1.0, 252), (67.5, y - 1.2, 157), m["sheet"], 0)
    sheet = printed(geo.box("iosheet", (w, 0.3, h), (cx, y - 0.45, z0), m["plate"], 0), arts["panel_io"][0], (x0, x1, z0, z1))
    holes = [ports.circle(6.0, 20, 79.0, 230.5), ports.circle(6.0, 20, 63.7, 230.5), case.rect(56.0, 67.8, 166.0, 178.2, 0.3, 1)]
    holes += [case.rect(px - 2.8, px + 2.8, pz - 6.7, pz + 6.7, 0.3, 1) for px in (72.55, 80.65) for pz in (200.6, 172.4)]
    for ob in (back, sheet):
        geo.cut(ob, [geo.prism("s", o, "y", y - 9, y + 3, None) for o in holes])
    big, small = case.rect(46.5, 88.5, 157.5, 408, 3), case.rect(47.2, 87.8, 158.2, 407.3, 3)
    wall = geo.loft("iowall", [geo.xz(big, case.PLATE - 0.8), geo.xz(big, y - 1), geo.xz(small, y - 1), geo.xz(small, case.PLATE - 0.8)], m["sheet"], False, False, True)
    out = [back, wall, sheet]
    out += upright(ports.dsub(m, arts, 25, 60.0, 344.6, y, "db25", posts=False) + ears(m, 60.0, 344.6, y, 47.04), 60.0, 344.6, -90)
    de9 = ports.dsub(m, arts, 9, 80.3, 325.7, y, male=True, posts=False) + ears(m, 80.3, 325.7, y, 24.99)
    for q in de9:
        if q.name.startswith("dface"):
            q.data.materials[0] = m["teal"]
            geo.move(q, (0, 0.6, 0))  # in front of the flange
    out += upright(de9, 80.3, 325.7, -90)
    for x, name in ((79.0, "ps2v"), (63.7, "ps2g")):
        out += ps2(m, arts, x, 230.5, y, name)
    for i, x in enumerate((83.2, 77.9, 72.7, 67.4)):  # four diagnostic lamps, from the left as one looks at the rear
        out += live.tag(f"lamp_diag_{i}", geo.cylinder("diag", 1.5, y - 0.3, y + 0.1, "y", m["black"], (x, 216.6), 12))
    out += usb_pair(m, 76.6, 200.6) + usb_pair(m, 76.6, 172.4)
    out += upright(ports.rj45(m, 61.9, 172.4, y + 0.8, 14.6, 13.0), 61.9, 172.4, 90)  # on its side, latch to the right
    for name, z in (("lamp_link", 176.4), ("lamp_net", 167.9)):  # two small windows at the latch
        out += live.tag(name, geo.box("netled", (1.5, 1.0, 1.5), (56.4, y + 0.95, z - 0.75), m["lampgrey"], 0))
    return out


def inlet(m):
    """Appliance inlet of the power supply, standing on end: earth pin to the viewer's left."""
    x, z = case.IEC
    y = case.PLATE - 1.2
    face, hole = geo.rrect(31, 22.4, 2.5, 3, x, z), ports.at(ports.iec_outline(27.4, 19.6, 5.2), x, z)
    body = geo.prism("inlet", face, "y", y - 19, y + 2.0, m["black"], 0.5, 1)
    geo.cut(body, [geo.prism("s", hole, "y", y - 16.5, y + 6, None)], m["black"])
    # down is the chamfered side; a turn of +90 about y brings it to larger x, the viewer's left
    return upright([body, *ports.blades(m, x, z, y)], x, z, -90)


def bracket(m, z, mat):
    return geo.box("bracket", (101, 1.0, 14.6), (26.6, case.SLOT - 1.6, z - 7.3), m[mat], 0)


def cards(m, arts):
    """Slot 1 graphics card, 2-4 blanks with the pressed logo, 5 sound card, 6 modem."""
    y = case.SLOT - 1.1
    zs = case.SLOT_Z
    out = [bracket(m, z, "zinc" if 0 < i < 4 else "bracket") for i, z in enumerate(zs)]
    out += ports.dsub(m, arts, 15, 57.7, zs[0], y, "vga", size=(16.3, 8.3, 24.99), posts=False)
    for s in (-1, 1):
        out += insert(m, 57.7 + s * 12.5, zs[0], y) + insert(m, 53.9 + s * 16.65, zs[4], y, 2.2, 1.4)
    out.append(geo.box("slotnotch", (9, 0.4, 0.9), (-18, y + 0.1, zs[0] - 6.4), m["black"], 0))
    for z in zs[1:4]:
        for dz in (4.4, -4.2):
            out.append(geo.box("rib", (34.5, 2.2, 2.6), (55.2, y, z + dz - 1.3), m["sheet"], 1.05, 2))
        out.append(wide(m, arts, "dell_press", 33.0, (12.9, y + 0.12, z + 0.1), *SHEET))
    z = zs[4]
    out += upright(ports.dsub(m, arts, 15, 53.9, z, y, "db15", posts=False), 53.9, z, 180)
    for x, c in ((27.8, "jblack"), (18.7, "jgreen"), (9.4, "jpink"), (0.3, "jblue"), (-9.0, "jyellow")):
        out += audio(m, x, z, y, c)
    out.append(mark(m, arts, "signs", 5.4, (18.5, y + 0.12, z + 4.6), *SHEET))
    out.append(mark(m, arts, "digital", 11.6, (-4.6, y + 0.12, z), *SHEET))
    z = zs[5]
    body = geo.box("rj11", (25, 9, 11.8), (10.7, y - 1.6, z - 5.9), m["black"], 0.4, 1)
    holes = []
    for x in (17.0, 4.6):
        o = [(-5.0, 3.2), (5.0, 3.2), (5.0, -2.6), (2.6, -2.6), (2.6, -4.4), (-2.6, -4.4), (-2.6, -2.6), (-5.0, -2.6)]
        holes.append(geo.prism("s", [(px + x, pz + z + 0.6) for px, pz in o], "y", y + 0.3, y + 6, None))
        out += [geo.box("rjc", (0.4, 4, 0.4), (x + 1.1 * (i - 1.5), y + 0.4, z + 3.0), m["gold"], 0) for i in range(4)]
    geo.cut(body, holes, m["void"])
    out.append(body)
    out.append(mark(m, arts, "linein", 10.2, (26.4, y + 0.12, z), *SHEET))
    out.append(mark(m, arts, "tophone", 11.0, (-4.2, y + 0.12, z + 0.4), *SHEET))
    return out


def fan(m, at, r, hub, mat):
    """What shows of a fan through its grille; the real one comes with the insides."""
    y = case.PLATE - 6
    out = [geo.cylinder("fill_hub", hub, y - 4, y, "y", mat, at, 24)]
    for i in range(7):
        a = 2 * math.pi * i / 7
        p = [(hub * 0.9 * math.cos(a), hub * 0.9 * math.sin(a)), (r * math.cos(a - 0.12), r * math.sin(a - 0.12)), (r * math.cos(a + 0.5), r * math.sin(a + 0.5)), (hub * 0.9 * math.cos(a + 0.62), hub * 0.9 * math.sin(a + 0.62))]
        out.append(geo.prism("fill_blade", ports.at(p, *at), "y", y - 4, y - 3, m["dark"]))
    return out


def fans(m):
    y = case.PLATE - 12
    out = [geo.box("fill_dark", (132, 1, 230), (-25, y, 160), m["void"], 0)]
    out += fan(m, case.PSU_FAN, 38, 15, m["bracket"]) + fan(m, case.CASE_FAN, 44, 17, m["tagwhite"])
    for r in (20, 28, 36):  # wire guard of the power supply's fan
        out.append(geo.pipe("fill_guard", [(case.PSU_FAN[0] + a, case.PSU_FAN[1] + b) for a, b in [*ports.circle(r, 28), (r, 0)]], 0.8, case.PLATE - 3.4, m["steel"], 3))
    for a in (45, 135):  # its struts
        q = [(math.cos(math.radians(a)) * 37 * s, math.sin(math.radians(a)) * 37 * s) for s in (-1, 1)]
        out.append(geo.pipe("fill_guard", [(case.PSU_FAN[0] + u, case.PSU_FAN[1] + v) for u, v in q], 0.8, case.PLATE - 3.8, m["steel"], 4))
    return out


def rear(m, arts):
    lx, lz = case.RING
    dark = geo.box("ringdark", (36, 1, 15), (lx, case.PLATE - 3.5, lz - 7.5), m["void"], 0)
    out = case.rear_plate(m) + case.slot_well(m) + case.lock_ring(m) + io(m, arts) + inlet(m) + cards(m, arts) + fans(m) + [dark]
    out.append(mark(m, arts, "barcode", 17.2, (22.8, case.PLATE + 0.15, 280.6), *SHEET))
    return out
