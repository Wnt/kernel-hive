"""NeXTstation Color N1200, the slab itself. Local frame: middle of the width x 0, front edge y 0, desk z 0.

Two castings: the lid (top, front and side walls with four ribs, two rear posts) and the tray (floor, low
walls, rear panel, heat-sink fins under the power supply). Sizes and sources: next.sources.md.
"""

import geo
import parts as small
import ports

from machines import next_bits as bits

W, D, H = 397.8, 364.5, 63.5
RIM, WALL = 6.4, 2.6  # foot of the lid, thickness of the casting
EDGE = 1.25  # the ribs stand out this much farther than the plain top band
BAND, RIB, PITCH = 50.1, 48.8, 7.0  # foot of the top band, head of the first rib, rib pitch
LOW = 3.9  # inset of the plain lower band
PANEL = 3.0
ROW = 17.5  # height of the connector row
# rear panel, from the middle; +x is on the viewer's left
SCSI, SERA, SERB, DSP, MON, PRN, RJ, BNC, IEC = 146.2, 110.5, 94.0, 66.0, 14.6, -32.0, -59.5, -80.5, -141.0
IEC_Z = 40.5
VENT0, STEP, SCREW = 181.2, 6.03, -2.0  # first column of the vents, their pitch; the lid screw
FIN0, FIN1, FIN_Z, FIN_Y = -100.5, -179.0, 24.2, 100.0  # the finned channel under the power supply
HB, HT = 188.0, 190.3  # half-width of the rear panel at its foot and head


def profile():
    """(inset, z) of the lid's outside from the top edge down."""
    out = [(EDGE + q, H - z) for q, z in geo.edge_arc(1.8, 3)]
    out += [(EDGE, BAND + 0.3), (EDGE + 0.3, BAND), (3.0, BAND - 0.1), (3.0, RIB + 0.1)]
    for k in range(4):
        p, z = 0.35 * k, RIB - PITCH * k
        out += [(p + 2.8, z), (p + 0.2, z - 3.1), (p + 0.2, z - 3.7), (p + 2.8, z - PITCH + 0.2)]
    z = RIB - 4 * PITCH
    return out + [(4.3, z - 0.1), (4.3, z - 1.4), (3.4, z - 1.7), (LOW, RIM + 0.8), (LOW + 0.8, RIM)]


def lid(m, arts):
    def lp(i, z, r=2.2):
        return geo.xy(geo.rrect(W - 2 * i, D - 2 * i, r, 2, 0, D / 2), z)

    loops = [lp(i, z) for i, z in profile()]
    inner = LOW + WALL
    loops += [lp(inner, RIM), lp(inner, H - WALL)]
    ob = geo.loft("lid", loops, m["case"])
    # the tray's rear panel stands in this opening
    gap = [(HT + 0.5, H - 5.6), (-HT - 0.5, H - 5.6), (-HB - 0.6, -2), (HB + 0.6, -2)]
    geo.cut(ob, [geo.prism("c", gap, "y", D - 13, D + 5, None)], m["case"])
    # diskette slot in the right side, with the finger notch below it
    x = W / 2
    slot = [(24, 42.4), (117.5, 42.4), (117.5, 48.9), (24, 48.9)]
    geo.cut(ob, [geo.prism("c", slot, "x", x - 14, x + 2, None)], m["dark"])
    notch = [(60.7, 35.1), (79.6, 35.1), (79.6, 43), (60.7, 43)]
    geo.cut(ob, [geo.prism("c", notch, "x", x - 4.2, x + 2, None)], m["case"])
    geo.cut(ob, [geo.cylinder("c", 0.9, x - 14, x + 2, "x", None, (98.3, 36.2), 8)], m["dark"])
    bits.shaded(ob, 24)
    out = [ob]
    # the grained field of the top ends 9 mm from the edge in a faint line that cuts the label's corner
    a, b, leg = W / 2 - 9 - EDGE, 9.0 + EDGE, 47.0
    line = [(-a, b), (a - leg, b), (a, b + leg), (a, D - b), (-a, D - b)]
    for p, q in zip(line, line[1:] + line[:1], strict=True):
        out.append(seam(m, p, q))
    # corner label: long side towards the middle, words read from the front right corner
    leg = 39.0
    rect, asp = arts["corner"]
    k = leg / 2**0.5
    foot = geo.Vector((W / 2 - 7.5 - EDGE, 7.5 + EDGE, H + 0.12))
    along, away = geo.Vector((0.5**0.5, 0.5**0.5, 0)), geo.Vector((-(0.5**0.5), 0.5**0.5, 0))
    out.append(corner(m, foot, along, away, k, rect))
    out.append(bits.badge(m, arts, 16.0, (0, 1.4, 35.4)))
    return out


def seam(m, p, q, w=0.35):
    a, b = geo.Vector((*p, H + 0.04)), geo.Vector((*q, H + 0.04))
    n = (b - a).normalized().cross(geo.Vector((0, 0, 1))) * w / 2
    return geo.face("line", [a - n, a + n, b + n, b - n], (0, 0, 1), m["smooth"])


def corner(m, foot, along, away, k, rect):
    """Right-angled triangle, its long side 2 k; the picture's corner points down."""
    pts = [foot, foot + along * k + away * k, foot - along * k + away * k]
    ob = geo.face("corner", pts, (0, 0, 1), m["gloss"])
    lay = bits.pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = rect
    for lp in ob.data.loops:
        d = ob.data.vertices[lp.vertex_index].co - foot
        lay[lp.index].uv = (u0 + (u1 - u0) * (0.5 + d.dot(along) / (2 * k)), v0 + (v1 - v0) * d.dot(away) / k)
    return ob


def lips(m):
    """The sill of the diskette slot is bright on both sides of the finger notch; behind it is darkness."""
    x = W / 2
    return [geo.box("sill", (5.2, b - a, 0.35), (x - 4.0, (a + b) / 2, 42.4), m["dull"], 0) for a, b in ((24.2, 60.5), (79.8, 117.3))] + [
        geo.box("fill_slot", (3, 94, 7), (x - 12, 70.7, 42), m["black"], 0)]  # fmt: skip


def pan_faces(m, pan):
    """Outside of the tray keeps the grain, its inside is plain: the grain reads as blotches on a large bare floor."""
    me = pan.data
    me.materials.append(m["case"])
    k = len(me.materials) - 1
    for f in me.polygons:
        if f.normal.z < -0.2 or (abs(f.normal.z) < 0.3 and f.normal.dot(f.center - geo.Vector((0, D / 2, f.center.z))) > 0):
            f.material_index = k


def tray(m, arts):
    hw, y0, y1 = 189.0, 10.5, D - 0.4

    def lp(i, z, r=3.0):
        return geo.xy(geo.rrect(2 * (hw - i), y1 - y0 - 2 * i, r, 2, 0, (y0 + y1) / 2), z)

    pan = geo.loft("pan", [lp(2, 2.2), lp(0.4, 2.8), lp(0, 4), lp(0, 15), lp(2.5, 15), lp(2.5, 5)], m["smooth"])
    geo.cut(pan, [geo.box("c", (420, 40, 40), (0, D - 3 + 20, -5), None, 0)], m["case"])  # room for the rear panel
    pan_faces(m, pan)
    geo.cut(pan, [geo.prism("c", geo.rrect(150, 112, 3, 2, 43, D - 62), "z", 1.8, 2.65, None)], m["smooth"])  # recessed field of the label
    mid, wide = (FIN0 + FIN1) / 2, FIN0 - FIN1
    geo.cut(pan, [geo.box("c", (wide, D, 30), (mid, FIN_Y + D / 2, -5), None, 0)], m["case"])
    out = [pan, rear_panel(m)]
    # channel: roof, end and two sides, then five fins
    z0 = 2.4
    out.append(geo.box("roof", (wide + 5, D - PANEL - FIN_Y + 2, 2.4), (mid, (FIN_Y - 2 + D - PANEL) / 2, FIN_Z), m["case"], 0))
    out.append(geo.box("bulkhead", (wide + 5, 2.4, FIN_Z - z0 + 1), (mid, FIN_Y - 1.2, z0), m["case"], 0))
    for x in (FIN0 + 1.2, FIN1 - 1.2):
        out.append(geo.box("cheek", (2.4, D - PANEL - FIN_Y, FIN_Z - z0 + 1), (x, (FIN_Y + D - PANEL) / 2, z0), m["case"], 0))
    for i in range(5):
        x = FIN0 - 12.5 - 13.5 * i
        prof = [(FIN_Y - 1, z0), (D - 1.2, z0), (D, z0 + 1.2), (D, FIN_Z + 0.5), (FIN_Y - 1, FIN_Z + 0.5)]
        out.append(geo.prism("fin", prof, "x", x - 1.4, x + 1.4, m["case"]))
    for sx in (-1, 1):
        for y in (36.0, 332.0):
            x = sx * 153.0 if (sx > 0 or y < 100) else -72.0  # the rear left foot stands inside the fins
            out.append(geo.box("pad", (38, 38, 2.6), (x, y, 0), m["rubber"], 0))
    out.append(small.wide(m, arts, "under", 148, (43, D - 62, 2.57), (-1, 0, 0), (0, 1, 0)))
    return out


def rear_panel(m):
    z0, z1 = 2.4, H - 6.0
    lean = (HT - HB) / (z1 - 0)
    prof = [(HT, z1), (-HT, z1), (-HB - lean * z0, z0), (HB + lean * z0, z0)]
    ob = geo.prism("rearpanel", ports.rounded(prof, 2.0), "y", D - PANEL, D, m["case"])
    a, b = D - PANEL - 2, D + 2
    cuts = []
    for j, z in enumerate((46.4, 40.4, 34.4)):  # 46 columns; two of them give way to the screw
        for i in range(46):
            x = VENT0 - STEP * i
            if j < 2 and i in (30, 31):
                continue
            cuts.append(geo.cylinder("c", 1.95, a, b, "y", None, (x, z), 11))
    geo.cut(ob, cuts, m["void"])
    holes = [bits.hole(49.5, 13.4, SCSI, ROW - 0.6, a, b, 1.6), bits.hole(13.6, 13.6, SERA, ROW, a, b, 2), bits.hole(13.6, 13.6, SERB, ROW, a, b, 2),
             bits.hole(41, 12.6, DSP, ROW, a, b, 2.4), bits.hole(54.6, 12.8, MON, ROW, a, b, 2.4), bits.hole(33, 12.6, PRN, ROW, a, b, 2.4),
             geo.cylinder("c", 6.3, a, b, "y", None, (BNC, ROW + 3.6), 20), bits.hole(33.2, 25.0, IEC, IEC_Z, a, b, 1.0)]  # fmt: skip
    # RJ45 opening with the round thumb relief under it
    holes.append(bits.hole(16.4, 14.2, RJ, 18.5, a, b, 0.4))
    t = [(RJ - 7.6, 12.4)] + [(RJ - 7.6 * c, 11.4 - 7.2 * s) for c, s in ((1, 0.05), (0.87, 0.5), (0.5, 0.87), (0, 1), (-0.5, 0.87), (-0.87, 0.5), (-1, 0.05))] + [(RJ + 7.6, 12.4)]  # fmt: skip
    geo.cut(ob, holes, m["dark"])
    geo.cut(ob, [geo.prism("c", t, "y", D - 1.3, b, None)], m["case"])
    geo.cut(ob, [geo.box("c", (FIN0 - FIN1, 12, 40), ((FIN0 + FIN1) / 2, D, FIN_Z - 40), None, 0)], m["case"])
    return bits.shaded(ob, 24)


def hd50(m, arts, x, z, y):
    """SCSI-2 socket: 50 contacts in two rows, metal shell and a latch post at each end."""
    out = [geo.prism("flange", geo.rrect(48.6, 12.4, 1, 1, x, z), "y", y - 1.4, y - 0.4, m["dark"])]
    out.append(ports.dshell(m, 37.0, 6.2, x, z, y - 0.4, 4.6, 0.5, 0.8))
    out.append(ports.plate("hdface", ports.dshape(37.2, 6.4), x, z, y + 2.6, m["print"], arts["hd50"][0], (37.2, 6.4)))
    for s in (-1, 1):
        out.append(geo.box("latch", (1.6, 5.2, 9.6), (x + s * 21.6, y + 2.0, z - 4.8), m["steel"], 0.3, 1))
        out.append(geo.box("latchfoot", (3.2, 1.2, 9.6), (x + s * 22.6, y, z - 4.8), m["steel"], 0.3, 1))
    return out


def port_row(m, arts):
    """Connectors of the main board and the inlet of the power supply, behind the rear panel."""
    y = D - PANEL - 0.2
    out = hd50(m, arts, SCSI, ROW - 0.4, y)
    for x in (SERA, SERB):
        out.append(geo.prism("mdplate", geo.rrect(14.6, 14.6, 1, 1, x, ROW), "y", y - 2.2, y - 1.0, m["steel"]))
        out += ports.minidin(m, arts, x, ROW, y, "md8")
    for x, n in ((DSP, 15), (PRN, 9)):
        out.append(geo.prism("flange", geo.rrect(ports.DSUB[n][2] + 6.4, 12.2, 1.2, 1, x, ROW), "y", y - 1.0, y, m["steel"]))
        out += ports.dsub(m, arts, n, x, ROW, y, f"dsub{n}")
    out += bits.w3_plate(m, arts, MON, ROW, y, "w3")
    out += ports.rj45(m, RJ, ROW + 1.0, D - 1.6, 15.6, 13.4)
    z = ROW + 3.6
    c = ports.circle
    out.append(ports.turned("bnc", [(c(6.1, 18), y - 1), (c(6.1, 18), y + 3.4), (c(4.9, 18), y + 3.8), (c(4.9, 18), y + 17.6), (c(4.2, 18), y + 18), (c(4.0, 18), y + 17.6), (c(4.0, 18), y + 9)], m["steel"], BNC, z))  # fmt: skip
    out.append(ports.plate("bncwell", c(4.0, 18), BNC, z, y + 9.2, m["ptfe"]))
    out.append(geo.cylinder("bncpin", 1.0, y + 9, y + 14, "y", m["gold"], (BNC, z), 8, 0))
    for s in (-1, 1):
        out.append(geo.cylinder("bayonet", 1.0, z + s * 4.6, z + s * 6.0, "z", m["steel"], (BNC, y + 13), 8))
    return out + inlet(m, IEC, IEC_Z, D)


def inlet(m, x, z, y):
    """C14 inlet with its flush black flange."""
    fl = geo.prism("inlet", geo.rrect(32.6, 24.4, 1.2, 2, x, z), "y", y - 18, y + 0.8, m["dark"], 0.4, 1)
    geo.cut(fl, [geo.prism("c", ports.at(ports.iec_outline(24.4, 17.0, 4.6, 1.8, False), x, z), "y", y - 16.4, y + 3, None)], m["black"])
    return [fl, *ports.blades(m, x, z, y + 1.4, False)]


def prints(m, arts):
    """White symbols and texts of the rear panel. Those of the ports sit just above them."""
    y, z = D, 28.4
    out = []
    for n, x, dz in (("scsi", SCSI, 0.2), ("A", SERA, 0), ("B", SERB, 0), ("dsp", DSP, 0), ("screen", MON, 0.8), ("paper", PRN, 0), ("net", RJ - 9.6, 1.2)):
        out.append(bits.rear_print(m, arts, "i_" + n, {"scsi": 9.4, "A": 7.2, "B": 7.2, "dsp": 23.6, "screen": 8.0, "paper": 15.4, "net": 9.0}[n], x, z + dz - 0.2, y))
    out.append(bits.rear_print(m, arts, "volts", 18.5, -108.6, 32.6, y))
    out.append(bits.rear_print(m, arts, "warn", 27.6, -173.5, 41.6, y))
    return out


def screw(m, arts):
    """The one screw that holds the lid, in the vent field at the middle of the rear panel."""
    return ports.screw(m, arts, SCREW, 42.6, D - 0.2, 3.9, 2.4, "smooth", 18)


def fills(m):
    """Stand-ins for the power supply and the board: only darkness behind the holes."""
    return [geo.box("fill_vent", (282, 1, 18), (45, D - PANEL - 1.6, 31.4), m["void"], 0), geo.box("fill_psu", (72, 1, 26), (-141, D - 24, 26.5), m["void"], 0),
            geo.box("fill_row", (252, 1, 23), (37, D - PANEL - 4.6, 5.6), m["void"], 0)]  # fmt: skip


def far(mat):
    def lp(i, z):
        return geo.xy(geo.rrect(W - 2 * i, D - 2 * i, 2, 1, 0, D / 2), z)

    # the lowest strip stands upright: slanted, its bake rays would pick up the label underneath
    return [geo.loft("f", [lp(LOW + 0.6, 1.8), lp(LOW, 7), lp(3.4, 19), lp(2.2, 22), lp(1.2, 47), lp(EDGE, BAND), lp(EDGE, H - 1.5), lp(EDGE + 1.5, H)], mat)]
