"""What stands behind the doors of the ES40 pedestal, after one real machine: the front plate of the chassis, the
removable media, the disk cage on the left, the second shelf of disks below, and the inner sides of the doors.

Places were read off Wikimedia Commons IMG_0623 after squaring up the front plate (447 mm wide, 295 mm to its
shoulders); parts that stand proud of the plate were corrected with the solved camera. Same frame as es40_front.py.
"""

import math

import geo
import pipeline as pl
import ports as pt

from machines import es40_front as front
from machines import es40_live as live
from machines import es40_rear as rear

CF = -40.0  # front face of the chassis
PERF_A = (-218.0, 17.0, 577.0, 746.0)  # print of the upper left field: x0, x1, z0, z1
PERF_B = (12.0, 205.0, 412.0, 552.0)  # and of the blank plate
SHELF_Y, SBB, SBB0 = 18.0, 51.5, -195.4  # second shelf: fronts of its carriers, their pitch, the left edge


def disc(name, x, z, y, r, mat, n=12):
    """Dark hole or flat head: a disc facing the viewer."""
    return geo.loft(name, [geo.xz(pt.circle(r, n, x, z), y)], mat, True, False)


def head(m, x, z, y, r=3.4):
    """Pan head screw, light steel."""
    s = [(r, 0.0), (r, -1.0), (r * 0.6, -1.9)]
    return geo.loft("ps", [geo.xz(pt.circle(q, 10, x, z), y + d) for q, d in s], m["steel"], False, True)


def printed(name, m, rect, box, x0, x1, z0, z1, y):
    """Part of a print that covers `box`, on a flat front."""
    ob = geo.loft(name, [geo.xz([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y)], m["print"], True, False)
    if ob.data.polygons[0].normal.y > 0:
        ob.data.flip_normals()
    return front.uv(ob, rect, box)


def front_plate(m, arts):
    """Punched fields, ears, screws and locating holes of the front plate."""
    a, b = arts["perf"][0], arts["perf_b"][0]
    y = CF - 0.15
    out = [
        printed("perf", m, a, PERF_A, PERF_A[0], PERF_A[1], PERF_A[2], 696.0, y),
        printed("perf", m, a, PERF_A, -202.4, PERF_A[1], 696.0, PERF_A[3], y),
        # the blank plate over the free disk cage: a sheet of its own with a stepped right edge
        geo.box("cageplate", (207, 1.6, 153), (107.5, CF - 0.8, 404), m["plate"], 0.5, 1),
        printed("perf", m, b, PERF_B, *PERF_B, CF - 1.75),
        geo.box("fold", (235, 0.7, 0.8), (-100, CF - 0.1, 572), m["dark"], 0),
    ]
    for z in (437, 482, 507):  # tabs that hook the plate in
        out.append(geo.box("fold", (0.8, 0.7, 13), (211.4, CF - 0.3, z), m["dark"], 0))
        out.append(geo.box("fold", (0.8, 0.7, 11), (3.4, CF - 0.3, z), m["dark"], 0))
    # locating holes of the rack front, and the two ears with their little fields of holes
    for x, z, r in ((-213, 655, 5.6), (213, 654, 5.6), (-2, 414, 5.6), (218, 522, 2.7), (-219, 466, 2.6)):
        out.append(disc("hole", x, z, CF - 0.2, r, m["void"], 18))
    for z0, rows in ((667, 6), (603, 9)):
        for i in range(rows):
            for x in (206.6, 211.2) if i % 2 else (208.9, 213.5):
                out.append(disc("hole", x, z0 + 4.9 * i, CF - 0.2, 1.75, m["void"], 8))
    pts = [(-190, 411), (-39, 411), (31, 411), (183, 411), (31, 556), (183, 556), (-191, 565), (-60, 565), (-150, 577)]
    pts += [(205, 744), (218, 688), (-219, 682), (-219, 626), (-219, 590), (218, 566), (218, 480), (203, 556)]
    for n, (x, z) in enumerate(pts):
        out.append(head(m, x, z, CF - (1.6 if n in (2, 3) else 0.0), 3.4 if n < 8 else 2.2))
    return out


def side_screws(m):
    """Rows of small screws and holes in the sides of the chassis, as Compaq's video shows them."""
    out = []

    def dot(x, y, z, r, mat, s):
        ob = geo.loft(
            "sidedot",
            [
                geo.yz(pt.circle(q, 6, y, z), x + s * d)
                for q, d in ((r, 0.05), (r * 0.7, 0.9 if mat == "steel" else 0.1))
            ],
            m[mat],
            False,
            True,
        )
        out.append(ob)

    for s in (-1, 1):
        x = s * 223.5
        for i in range(8):
            dot(x, -24 + 27 * i, 566, 2.3, "steel", s)
        for i in range(5):
            dot(x, -28, 424 + 56 * i, 1.8, "void", s)
            dot(x, 166, 420 + 62 * i, 2.3, "steel", s)
        for y, z in (
            (40, 640),
            (46, 640),
            (40, 634),
            (96, 640),
            (102, 640),
            (96, 634),
            (140, 500),
            (146, 500),
            (140, 494),
        ):
            dot(x, y, z, 1.3, "void", s)
        if s < 0:
            for i in range(17):
                dot(x, 200 + 29 * i, 690, 2.0, "steel", s)
                dot(x, 200 + 29 * i, 410, 2.0, "steel", s)
    return out


def media(m):
    """Blue-grey bezel, one piece: diskette drive, two grooved blanks and the CD-ROM drive in a recess."""
    k, x, y = m["drive"], 108.0, CF - 15.0
    ob = geo.box("bezel", (170, 21, 170), (x, y + 10.5, 575), k, 2.2, 2)
    geo.cut(ob, [geo.box("c", (150.4, 6, 137), (107.6, y, 577.4), None, 0)], k)
    geo.cut(ob, [geo.box("c", (104.4, 6, 27), (109.5, y, 714.6), None, 0)], k)
    out = [
        ob,
        geo.box("baylip", (156, 9, 2), (110, CF - 5, 746.5), m["plate"], 0.3, 1),
        head(m, 108, 749.6, CF - 0.4, 2.6),
    ]
    x, w = 107.6, 149.0

    def bay(z, h):
        out.append(geo.box("bay", (w, 6, h - 0.7), (x, y + 4.0, z), k, 0.8, 1))
        return out[-1]

    f = y + 1.0  # faces lie 1 mm behind the rim
    for z in (623.0, 668.5):  # blanks: three sunk grooves and the seam of the lower edge
        bay(z, 45.4)
        for q in (5.0, 9.6, 14.2, 18.8):
            out.append(geo.box("baygroove", (137, 0.5, 1.1), (x, f - 0.05, z + q), m["dark"], 0))
            out.append(geo.box("baygroove", (137, 1.0, 0.8), (x, f - 0.1, z + q - 0.9), k, 0))
    drive = bay(577.8, 45.0)
    # a dark line round the front of the tray, then the mouth behind it
    rim = geo.box("traygap", (135.4, 0.5, 22.4), (x, f - 0.05, 597.6), m["dark"], 0)
    moving, still = live.cd_tray(m, x, 598.7, f + 0.5, CF + 6.0, [rim, drive, ob])
    out += live.tag("tray_cd", geo.box("tray", (134, 1.6, 21), (x, f - 0.3, 598.3), k, 0.7, 1), *moving)
    out += [rim, *still]
    out.append(geo.box("ejectgap", (15, 0.5, 5.8), (166, f - 0.05, 583.3), m["dark"], 0))
    out += live.tag("button_cd", geo.box("eject", (14, 1.8, 4.8), (166, f - 0.6, 583.8), k, 0.6, 1))
    out += live.tag("lamp_cd", geo.box("cdlamp", (3.4, 0.8, 1.8), (132, f - 0.2, 585.6), m["plate"], 0.2, 1))
    # diskette drive: sunk slot with a finger pocket in its middle, button at the lower right
    out.append(geo.box("fdface", (103, 5, 25.8), (109.5, y + 3.6, 715.2), k, 0.6, 1))
    g = y + 1.1
    out.append(geo.box("fdslot", (96, 0.5, 3.4), (109.5, g - 0.05, 730.4), m["dark"], 0))
    out.append(geo.box("fdpocket", (34, 0.6, 14), (110, g - 0.1, 723.0), m["shade"], 0))
    out.append(geo.box("fdflap", (33, 1.6, 6.6), (110, g - 0.5, 716.4), m["blue"], 0.5, 1))
    for q in (-33, 32.5):  # raised brows either side of the pocket
        out.append(geo.box("fdbrow", (30, 2.2, 2.2), (110 + q, g - 0.8, 727.9), k, 0.6, 1))
    out.append(geo.box("fdejectgap", (11.6, 0.5, 6), (149, g - 0.05, 717.6), m["dark"], 0))
    out += live.tag("button_fd0", geo.box("fdeject", (10.8, 2.6, 5.2), (149, g - 1.0, 718), k, 0.5, 1))
    out += live.tag("lamp_fd0", geo.box("fdlamp", (3.4, 0.8, 1.6), (76, g - 0.2, 719.6), m["amber"], 0.2, 1))
    return out


CAGE = (-207.0, -23.0, 421.0, 549.0)  # opening of the disk cage


def disks(m):
    """Disk cage: two blanks and four hot-swap carriers with red latches; their label strips are left blank."""
    x0, x1, z0, z1 = CAGE
    y = CF - 3.4
    out = [rear.holed("cagerim", -222.6, 2.0, 404.4, 557.5, y, [(x0, x1, z0, z1)], m["zinc"], 3.3, None, -1)]
    for a, b, h0, h1, s in (
        (-222.6, 2.0, 557.5, 557.5, 0),
        (-222.6, 2.0, 404.4, 404.4, 0),
        (-222.6, -222.6, 404.4, 557.5, 1),
        (2.0, 2.0, 404.4, 557.5, 1),
    ):
        size = (0.6, 3.3, h1 - h0) if s else (b - a, 3.3, 0.6)
        out.append(geo.box("cagerim", size, ((a + b) / 2, y + 1.7, h0 - (0 if s else 0.3)), m["zinc"], 0))
    out.append(
        geo.box("cagerim", (184, 5, 2.2), (-115, y + 0.6, z0 - 2.0), m["steel"], 0.4, 1)
    )  # bright sill under the disks
    for x, z in ((-190, 553), (-39, 553), (-190, 411.5), (-39, 411.5)):
        out.append(head(m, x, z, y))
        out[-1].name = "cs"
    h = z1 - z0 - 3
    f = CF + 3.0
    k = m["black"]
    for i in range(2):  # blanks, a latch at the top and one at the foot
        x = -189.4 + 31.6 * i
        out.append(geo.box("disk", (30.4, 40, h), (x, f + 20, z0 + 1.5), k, 1.0, 1))
        out.append(geo.box("diskseam", (0.6, 0.5, h - 6), (x - 1.5, f - 0.1, z0 + 4), m["void"], 0))
        for z, d in ((519, 9.0), (433, 8.0)):
            out.append(geo.box("disklatch", (9.4, 6, d), (x - 7.5, f - 2.0, z), m["lampoff"], 1.0, 1))
    for i in range(4):
        x = -126.6 + 29.5 * i  # middle of the carrier
        a, b = x - 7.6, x + 6.6  # latch side and air side
        out.append(geo.box("disk", (28.4, 36, h), (x, f + 25, z0 + 1.5), k, 0.8, 1))
        out.append(geo.box("disk", (11.6, 8, h), (a, f + 4.5, z0 + 1.5), k, 0.8, 1))
        out.append(
            geo.loft(
                "diskred",
                [
                    geo.yz([(f + 3, 514), (f - 1.0, 514), (f - 3.6, 524), (f - 3.0, 536), (f + 3, 538)], q)
                    for q in (a + 5.2, a - 5.2)
                ],
                m["latch"],
            )
        )
        out.append(geo.box("disktag", (10.6, 1.2, 47), (a, f - 0.2, 459), m["teal"], 0.3, 1))
        for q in (b - 2.4, b + 5.0):  # light ribs before the opening for the air
            out.append(geo.box("diskfin", (1.8, 10, 46), (q, f + 4, 499), m["plate"], 0.3, 1))
        out.append(geo.box("diskpad", (13.4, 5, 32), (b, f + 5, 464), k, 0.6, 1))
        out.append(geo.box("diskpull", (10.4, 7, 29), (b, f + 1.5, 426.5), m["plate"], 0.8, 1))
        for q in (b - 3.6, b + 3.6):
            out.append(geo.box("diskclip", (2.2, 5, 5.5), (q, f + 1.5, 457), m["steel"], 0.6, 1))
    return out


def blue_rails(m):
    """Slotted steel uprights of the lower compartment, holes at the rack's pitch."""
    out = []
    for s in (-1, 1):
        x = s * 232.0
        out.append(geo.box("upright", (20.4, 1.4, 346), (x, -0.6, 24), m["zinc"], 0.3, 1))
        out.append(geo.box("upright", (1.4, 34, 346), (s * 221.8, 16, 24), m["zinc"], 0))
        z, step = 34.0, (15.9, 15.9, 12.7)
        for i in range(23):
            out.append(disc("hole", x, z, -1.4, 3.3, m["void"], 8))
            z += step[i % 3]
        for z in (214, 352):
            out.append(head(m, x, z + 1, -1.3, 4.6))
    return out


def shelf(m):
    """Second shelf under the chassis: eight wide carriers, four of them with a blank turquoise tag."""
    k, y, z0, z1 = m["drive"], SHELF_Y, 215.0, 364.0
    x0, x1 = SBB0, SBB0 + 8 * SBB
    out = [
        geo.box("shelfbody", (428, 230, 1.4), (4, y + 105, z0 - 5), m["zinc"], 0),
        geo.box("shelfbody", (428, 230, 1.4), (4, y + 105, z1 + 2), m["zinc"], 0),
        geo.box("shelfback", (440, 2, 166), (0, y + 215, z0 - 5), m["dark"], 0),
        geo.box("shelfpost", (14, 40, 160), (x0 - 9, y + 23, z0 - 4), m["dark"], 0.5, 1),
        geo.box("shelflip", (x1 - x0, 6, 3.4), ((x0 + x1) / 2, y + 6, z0 - 4.4), k, 0.5, 1),
    ]
    for i in range(8):
        x = SBB0 + SBB * (i + 0.5)
        out.append(geo.box("sbb", (SBB - 1.4, 200, z1 - z0), (x, y + 102, z0), k, 1.4, 1))
        out.append(geo.box("sbbface", (24, 4, z1 - z0 - 14), (x, y + 0.6, z0 + 10), k, 1.0, 1))
        for q in (-22, -18, -14.4, 14.4, 18, 22):  # upright ribs, three each side
            out.append(geo.box("sbbrib", (1.8, 5, z1 - z0 - 8), (x + q, y + 0.4, z0 + 5), k, 0))
        out.append(geo.box("sbbtab", (22, 6, 7), (x, y - 0.6, z0 + 0.6), k, 0.8, 1))
        if i < 4:
            out.append(geo.box("sbbtag", (9.4, 1.0, 50), (x + 5.4, y - 1.7, 252), m["teal"], 0.2, 1))
            for q, what, mat in ((1.0, "shelf", "green"), (5.0, "fault", "amber")):
                out += live.tag(f"lamp_{what}_{i}", geo.box("sbblamp", (2.4, 0.8, 1.6), (x + q, y - 1.6, 239), m[mat], 0.2, 1))
        if i == 6:  # bus terminator in the seventh place
            out.append(geo.box("sbbplug", (14, 20, 52), (x + 2, y - 9, 262), m["plate"], 3.0, 2))
    return out


# --- insides of the doors ----------------------------------------------------------------------------


def back(x, z):
    return front.belly(x, z) + front.WALL


def limit(x, z):
    """How far to the rear a rib may reach: the control panel, the media bezel, then the chassis are behind it."""
    if z < front.SPLIT:
        return -22.0
    if 572.0 < z < 752.0 and x > -118.0:
        return -76.5 if x < 20.0 else -57.5
    return -47.5


def rib(m, z, h, deep, x0, x1, mat="shade", n=6):
    """Level rib that follows the bowed inner face."""
    w = front.width(z) - 10.0
    x0, x1 = max(x0, -w), min(x1, w)
    bm = geo.bmesh.new()
    rows = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        y = back(x, z)
        e = max(y + 0.4, min(y + deep, limit(x, z)))
        rows.append(
            [
                bm.verts.new(p)
                for p in ((x, y - 1.0, z - h / 2), (x, e, z - h / 2), (x, e, z + h / 2), (x, y - 1.0, z + h / 2))
            ]
        )
    for a, b in zip(rows, rows[1:]):
        for j in range(3):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1][::-1])
    return finish(bm, "doorrib", m[mat])


def finish(bm, name, mat):
    bm.normal_update()
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(30))
    return ob


def slit(m, z0, z1, x0, x1, off=0.5, mat="dark", n=4):
    """Dark opening seen from behind."""
    bm = geo.bmesh.new()
    rows = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        rows.append([bm.verts.new((x, back(x, z) + off, z)) for z in (z0, z1)])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((b[0], a[0], a[1], b[1]))
    return finish(bm, "doorslit", m[mat])


def post(m, x, z0, z1, deep, w=3.0, n=4):
    """Upright rib; it follows the lean of the inner face."""
    bm = geo.bmesh.new()
    rows = []
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        y = back(x, z)
        e = max(y + 0.6, min(y + deep, *(limit(x + s, z + t) for s in (-w, w) for t in (-20, 20))))
        rows.append(
            [
                bm.verts.new(p)
                for p in ((x - w / 2, y - 1.0, z), (x - w / 2, e, z), (x + w / 2, e, z), (x + w / 2, y - 1.0, z))
            ]
        )
    for a, b in zip(rows, rows[1:]):
        for q in range(3):
            bm.faces.new((a[q + 1], a[q], b[q], b[q + 1]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])
    return finish(bm, "doorrib", m["shade"])


def hinge(m, z0, z1):
    """Zinc strip along the hinge side: a flat leg on the pillar, a lip, screws, and a bracket at each end."""
    y = max(front.pillar(z0), front.pillar(z1)) + 4.0
    out = [
        geo.box("hingestrip", (24, 1.4, z1 - z0), (-233.5, y + 0.7, z0), m["zinc"], 0.4, 1),
        geo.box("hingestrip", (1.4, 26, z1 - z0), (-245.6, y + 13, z0), m["zinc"], 0.4, 1),
    ]
    for z in (z0 + 12, z1 - 16):
        out.append(geo.box("hingestrip", (20, 26, 2), (-235, y + 13, z), m["zinc"], 0.4, 1))
        out.append(geo.box("hingestrip", (2, 26, 26), (-225, y + 13, z - 24), m["zinc"], 0.4, 1))
    for i in range(5):
        z = z0 + 26 + (z1 - z0 - 58) * i / 4
        out.append(
            geo.loft(
                "hingescrew",
                [geo.xz(pt.circle(r, 10, -235, z), y + d) for r, d in ((3.6, 1.4), (3.6, 2.6), (2.0, 3.4))],
                m["chrome"],
                False,
                True,
            )
        )
    return out


def upper_inside(m, arts):
    """[parts of the upper door], [parts of the small door]."""
    up, small = hinge(m, 392.0, 742.0), []
    for z in front.GROOVES[1:6]:
        up += [rib(m, z - 13, 2.4, 13, -203, -118, n=2), slit(m, z - 10, z - 3, -199, -122, n=2)]
        small += [
            rib(m, z - 13, 2.4, 11, 16, 202, n=5),
            slit(m, z - 10, z - 3, 24, 108, n=3),
            slit(m, z - 10, z - 3, 114, 198, n=3),
        ]
    small += [
        rib(m, 586, 2.4, 9, -106, 202),
        rib(m, 734, 2.4, 9, -106, 202),
        post(m, -103, 588, 734, 9),
        post(m, 20.5, 588, 734, 9),
        post(m, 111, 588, 734, 11),
    ]
    pane = slit(m, 614, 691, front.WIN[0], front.WIN[1], -8.0, "smoke", 4)  # the smoked window seen from behind
    r = arts["smoke"][0]
    for q in pl.layer(pane.data, "art").data:
        q.uv = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    small.append(pane)
    up += [post(m, -204, 584, 738, 13), post(m, -119.6, 584, 738, 13), rib(m, 760, 2.4, 18, -200, 200)]
    for z in front.GROOVES[6:11]:
        up.append(rib(m, z - 13, 2.4, 18, -203, 203))
        for a, b in ((-198, -112), (-104, 0), (8, 104), (112, 198)):
            up.append(slit(m, z - 10, z - 3, a, b, n=2))
    return up + band(m, 0) + [post(m, x, 386, 566, 18) for x in (-204, -108, 4, 108, 204)], small


def band(m, n):
    """Black plastic frame behind a glossy band; the band itself is only a skin seen from the front."""
    a, b = front.STRIPS[n]
    w = front.width((a + b) / 2) - 5.0  # inside the step of the middle part, or its ends show beside the band
    out = [slit(m, b - 3, a + 3, -w, w, -6.0, "dark", 8)]
    for z in (a + 1.5, b - 1.5):
        out.append(rib(m, z, 3.0, 20, -204, 204, "dark"))
    return out


def lower_inside(m):
    out = hinge(m, 34.0, 368.0)
    for z in front.GROOVES[11:]:
        out.append(rib(m, z - 13, 2.4, 18, -203, 203))
        for a, b in ((-198, -112), (-104, 0), (8, 104), (112, 198)):
            out.append(slit(m, z - 10, z - 3, a, b, n=2))
    out += band(m, 1) + band(m, 2) + [rib(m, 366, 2.4, 18, -200, 200), rib(m, 42, 2.4, 18, -190, 190)]
    return out + [post(m, x, 46, 364, 18) for x in (-198, -108, 4, 108, 198)]


def fittings(m):
    """On the cabinet: hinge ears at the left, latch plates at the right post, rails beside the chassis."""
    out = []
    for z in (688, 436, 352, 48):
        out += [
            geo.box("ear", (15, 12, 24), (-230.5, -5.6, z), m["zinc"], 0.5, 1),
            head(m, -230.5, z + 7, -11.6, 2.8),
            head(m, -230.5, z + 17, -11.6, 2.8),
        ]
    for z in (606, 252):
        out.append(geo.box("latchplate", (15, 1.4, 84), (240, -0.6, z), m["black"], 0.4, 1))
        out += [head(m, 240, z + 12, -1.3, 4.0), head(m, 240, z + 70, -1.3, 4.0)]
        out.append(geo.box("latchhole", (9, 0.5, 36), (237, -0.1, z - 44), m["void"], 0))
    for s in (-1, 1):
        out.append(geo.box("siderail", (15, 700, 50), (s * 213, 347, 699.5), m["shade"], 0.6, 1))
        for i in range(6):
            out.append(
                geo.loft(
                    "sidedot",
                    [geo.yz(pt.circle(q, 8, 50 + 118 * i, 728), s * (220.5 + d)) for q, d in ((3.2, 0.05), (2.4, 1.2))],
                    m["steel"],
                    False,
                    True,
                )
            )
    out.append(geo.box("latchplate", (16, 1.6, 52), (213, -5, 699), m["black"], 0.3, 1))
    out += [head(m, 214, 710, -5.8, 4.2), head(m, 214, 742, -5.8, 4.2)]
    return out
