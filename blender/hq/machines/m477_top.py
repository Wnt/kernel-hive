"""M477fdw: scanner unit with its glass, lid with the document feeder, tilted touch panel. Same axes and sources as m477_case.py."""



import geo
from geo import Vector
from machines.m477_case import block, cuts, inset, sign, slab
from ports import rounded

SX, SF, SB = 208.0, -98.0, 211.0  # scanner unit in plan
SEAM = 354.0  # joint between the unit and its lid
Z0, TOP = 364.6, 403.0  # upper face of the lid plate, top of the feeder
FF, FB = -97.0, 212.0  # front and rear of the feeder
FX0, FX1 = -209.0, 133.6
WELL = (-72.0, -53.0, 163.0)  # feeder tray: left end, front, rear


def base(m):
    r = (18, 18, 18, 18)
    prof = [(10, 331), (8.5, 331), (1.2, 340.4), (0, 343), (0, 352.6), (0.6, SEAM - 0.7)]
    ob = geo.loft("scanner", [geo.xy(inset(-SX, SX, SF, SB, r, i, 7), z) for i, z in prof], m["white"])
    solid_cut = block(-215, -SX + 1.4, -88.9, -88.0, 325, 360)
    cuts(ob, geo.loft("c", [geo.xy(inset(-SX, SX, SF, SB, r, i, 7), z) for i, z in ((12, 333.5), (4, 343), (3, 360))], None), solid_cut)
    out = [ob]
    # upper frame with the two glasses (ESTIMATE from 366679373871/02)
    top = slab("frame", (-SX + 2.6, SX - 2.6, SF + 2.6, SB - 2.6, SEAM - 3.4, SEAM - 0.9), 15.5, m["white"], 0, 0, 6)
    cuts(top, block(-108, 194, -78, 146, 340, 360), block(-146, -124, -78, 146, 340, 360), block(-196, -170, -70, 60, SEAM - 2.2, 360))
    out.append(top)
    out.append(block(-109, 195, -79, 147, SEAM - 3.6, SEAM - 1.3, m["pane"], 0, "platen"))
    out.append(block(-147, -123, -79, 147, SEAM - 3.6, SEAM - 1.5, m["black"], 0, "strip"))
    # ribs under the unit that keep the paper down, uneven as in the frame edesta-suoraan-valoisa
    for x in (-100, -88, -73, -60, -45, -37, -22, -13, -4, 5, 19, 28, 37, 54, 75):
        out.append(geo.prism("rib", [(SF + 9.6, 331.5), (SF + 9.6, 329.4), (SF + 13, 328.2), (-14, 325.5), (-10, 331.5)], "x", x - 0.8, x + 0.8, m["white"]))
    # hinge sockets at the rear
    for x in (-119.5, 133.6):
        out.append(block(x - 13.6, x + 13.6, SB - 1, SB + 1.2, 345.6, 352.5, m["white"], 0.6, "tab", 1))
        out.append(block(x - 12, x + 12, SB + 0.9, SB + 1.3, 346.6, 349.6, m["strip"], 0, "tabgap"))
    for x in (-18, -75):
        out.append(block(x - 3.4, x + 3.4, SB - 2, SB + 5, 344.5, 353, m["black"], 0.6, "hinge", 1))
    out.append(block(-72, -21, SB - 1, SB + 2.4, 349, 353.2, m["grey"], 0.5, "hinge", 1))
    out.append(block(-56, -33, SB - 1, SB + 3.4, 341.5, 346.3, m["white"], 0.6, "tab", 1))
    out.append(block(-57, -36, SB, SB + 5, 346.5, 353.5, m["black"], 1.0, "hinge", 1))
    return out


def crown(x):
    """The feeder's top falls away towards the left."""
    return TOP - 4.0 * max(0.0, (-165 - x) / 44) ** 2


def lid(m, arts):
    plate = slab("lid", (-SX, SX, SF, SB, SEAM + 0.7, Z0), (18, 18, 18, 18), m["white"], 2.4, 0.6, 7)
    cuts(plate, block(-215, -SX + 1.4, -88.9, -88.0, 350, 370))
    foam = block(-112, 198, -82, 150, SEAM - 0.6, SEAM + 0.6, m["foam"], 0, "foam")
    r = (16, 16, 24, 5)
    loops = [geo.xy(inset(FX0, FX1, FF, FB, r, 0, 7), Z0 - 1)]
    for i, a in geo.edge_arc(3.0, 4)[::-1]:
        loops.append(geo.xy(inset(FX0, FX1, FF, FB, r, i, 7), lambda x, y, a=a: crown(x) - a))
    # dark mechanism and scanning strip on the underside, at the left
    under_l = [block(-146, -124, -82, 150, SEAM - 0.2, SEAM + 0.9, m["black"], 0, "strip"), block(-196, -160, -74, 160, SEAM + 0.2, SEAM + 0.9, m["black"], 0, "mech")]
    under_l += [block(-190, -168, -64 + i * 28, -52 + i * 28, SEAM - 0.4, SEAM + 0.6, m["grey"], 0, "mech") for i in range(8)]
    ob = geo.loft("feeder", loops, m["white"])
    # the wings hang free over the output tray; the front one starts its foot further left than the rear one
    for foot, y0, y1 in ((0, -130, 40), (25, 40.01, 260)):
        under = [(3 + foot, 350), (3 + foot, 365.2), (7 + foot * 0.95, 367), (14.7 + foot * 0.9, 371.8), (61, 379.0), (106, 386.2), (124, 389.2), (131, 393.5), (134.5, 400), (150, 400), (150, 350)]
        cuts(ob, geo.prism("c", under, "y", y0, y1, None))
    x0, y0, y1 = WELL
    cuts(ob, geo.prism("c", [(x0, 381), (14, 381), (14, 350), (150, 350), (150, 430), (x0, 430)], "y", y0, y1, None))
    cuts(ob, block(-200, x0 - 4, FF + 6, FB - 6, 340, 394))  # hollow of the feeder
    # cover joints: across both wings, along the front edge, round the rear corner
    for a, b in ((-105, -53.5), (163.5, 208)):
        cuts(ob, block(-22.5, -21.5, a if a > 0 else -88.4, b, 401.0, 410))
    cuts(ob, block(-215, -21.6, -88.9, -88.0, 397.0, 410), block(-215, -207.4, -88.9, -88.0, 350, 410))
    cuts(ob, block(-215, -208.5, -87, 162, 385.3, 385.8), block(-215, -206.8, 163.9, 215, 384.9, 385.9), block(-215, -206.8, 162.9, 163.9, 350, 385.9))
    cuts(ob, block(-206, -169, 211.2, 215, 385, 386))
    out = [plate, foam, ob, *under_l]
    out.append(block(-190, x0 - 1, FF + 8, FB - 12, Z0 - 0.4, Z0 + 0.6, m["black"], 0, "fill_feeder"))
    out += hump(m)
    # exit of the feeder: smoky wall between the wings
    out.append(block(13.6, 14.6, -52.8, 162.8, Z0, 381, m["grey"], 0, "exit"))
    for i in range(12):
        out.append(block(14, 17, -46 + i * 18.4, -44.6 + i * 18.4, Z0, 380, m["grey"], 0.2, "exitrib", 1))
    return out + in_tray(m) + out_stack(m)


def hump(m):
    """Raised strip at the rear of the feeder, over the hinges, with its cooling slots."""
    x0, x1 = -170.2, -8.8
    low = slab("hump", (x0, x1, 200, 225.9, 354.6, 385.2), (0.3, 5, 5, 0.3), m["white"], 0.6, 2.0, 4)
    slots = [block(-108.6 - i * 5.98, -106.2 - i * 5.98, 222.6, 230, 364.6, 381.4) for i in range(6)]
    geo.cut(low, slots, m["black"])
    geo.cut(low, [block(-99.8, -93.4, 222.6, 230, 365.7, 372, r=0.9)], m["black"])
    grooves = [block(-104.7 - i * 5.98, -104.2 - i * 5.98, 225.5, 230, 357, 384) for i in range(7)]
    geo.cut(low, grooves)
    up = geo.prism("humptop", [(200, 386), (225.9, 386), (225.9, 393.6), (213, 399.8), (200, 399.8)], "x", x0, x1, m["white"], 1.6, 3)
    cuts(up, block(-22.5, -21.5, 212.3, 230, 380, 410))
    cuts(low, block(-22.5, -21.5, 225.2, 230, 354, 390))
    return [low, up]


def in_tray(m):
    """Feeder input: level floor with two slots, then the ramp, two paper guides."""
    x0, y0, y1 = WELL
    a, b = y0 + 0.3, y1 - 0.3
    floor = block(x0 + 0.2, 20.6, a, b, 380.6, 382.2, m["dark"], 0, "well")
    cuts(floor, block(-24.4, -17.6, -48, 157, 370, 390))
    ramp = geo.prism("ramp", [(21.4, 381.6), (21.4, 386.2), (131.6, 402.2), (133.4, 401.4), (133.4, 390), (131, 389.2), (30, 378.4)], "y", a, b, m["dark"], 0.7, 2)
    out = [floor, ramp]
    out.append(block(-26, -15, -49, 158, 377.5, 379, m["strip"], 0, "rack"))
    out.append(block(x0 + 0.3, x0 + 1.2, a, b, 381, 396, m["dark"], 0, "wall"))
    for s, y, h in ((1, 103.0, 31.0), (-1, 5.0, 31.0)):  # rear guide, front guide
        g = [(-56, 382.6), (4, 382.6), (4, 382.6 + h - 4), (1.5, 382.6 + h), (-53.5, 382.6 + h), (-56, 382.6 + h - 4)]
        out.append(geo.prism("sideguide", rounded(g, 1.6, 2), "y", y - 1.6, y + 1.6, m["dark"], 0.7, 2))
        out.append(slab("sidefoot", (-56, 14, min(y, y - s * 27), max(y, y - s * 27), 382.3, 384.4), 5, m["dark"], 0.6, 0, 4, 2))
    # ribs under the ramp's end
    for i in range(14):
        out.append(block(126, 131.6, -44 + i * 15.4, -42.9 + i * 15.4, 386.8, 390.4, m["dark"], 0, "rampend"))
    return out


def out_stack(m):
    """Output tray on the lid: a flat dark sheet with a wedge on it that dips in the middle."""
    y0, y1 = -74.6, 169.2
    sheet = geo.prism("sheet", rounded([(15, Z0 - 0.8), (209.6, Z0 - 0.8), (209.6, 356.6), (211.4, 356.6), (211.4, Z0 + 0.4), (210.4, Z0 + 1.2), (15, Z0 + 1.2)], 0.4, 1), "y", y0, y1, m["dark"])
    cuts(sheet, block(209.0, 214, y0 - 1, y0 + 2.4, 350, 358.6), block(209.0, 214, y1 - 2.4, y1 + 1, 350, 358.6))
    secs = []
    ys = [-56, -54.4, -50, -30, -2, 20, 44, 68, 93, 120, 144, 148.2, 149.8]
    for i, y in enumerate(ys):
        t = (y - 46) / 100
        h = 377.8 + 6.2 * t * t
        pull = 3.0 if i in (0, len(ys) - 1) else 0.8 if i in (1, len(ys) - 2) else 0
        secs.append([Vector(q) for q in ((18, y, Z0), (206.8 - pull, y, Z0), (204.6 - pull, y, h - 1.6 - pull * 0.4), (202.9 - pull, y, h - pull * 0.4),
                                         (110, y, 367 + (h - 367) * 0.52 - pull * 0.3), (18, y, Z0 + 1.6))])  # fmt: skip
    wedge = geo.loft("wedge", secs, m["dark"])
    for y in (-1.4, 92.4):
        cuts(wedge, block(171.8, 214, y - 0.4, y + 0.4, 350, 400))
        cuts(sheet, block(203, 214, y - 0.4, y + 0.4, 350, 367))
    cuts(wedge, geo.prism("c", [(171.4, 376), (172.2, 376), (172.2, 400), (171.4, 400)], "y", -1, 92, None))
    return [sheet, wedge]


# --- touch panel -----------------------------------------------------------

PC = (-144.9, -143.8, 371.0)  # middle of the glass
TILT = -56.3
PW, PH = 128.6, 99.0
LCD = (95.04, 53.86)
LCD_Z = 2.4  # its middle over the middle of the glass


def tilted(ob):
    return geo.move(ob, PC, (TILT, 0, 0))


def panel(m, arts):
    def lp(i, y, r=9.0, dz=0.0):
        return geo.xz(geo.rrect(PW - 2 * i, PH - 2 * i, max(r - i, 1), 6, 0, dz), y)

    glass = geo.loft("face", [lp(0.9, 0), lp(0.35, 0.25), lp(0, 0.8), lp(0, 2.6), lp(0.8, 2.6)], m["gloss"])
    back = geo.loft("panelback", [lp(0.8, 2.5), lp(0.2, 3.0), lp(0.2, 9.0), lp(1.4, 12.5), lp(5, 15.4), lp(11, 16.6)], m["white"])
    # bright hairline round the active field: 109 x 70 mm
    hair = []  # the video frames show only the upright two plainly
    for w, h, x, z, c in ((109.4, 0.35, 0, 35.9, "hair"), (109.4, 0.35, 0, -34.2, "hair"), (0.35, 70.1, -54.6, 0.85, "grey"), (0.35, 70.1, 54.6, 0.85, "grey")):
        hair.append(block(x - w / 2, x + w / 2, -0.12, 0.5, z - h / 2, z + h / 2, m[c], 0, "hair"))
    screen, edge = geo.crt_face(LCD[0] + 0.8, LCD[1] + 0.8, None, -0.1, LCD_Z, LCD, m["screen"], m["gloss"], 1, corner=0)
    keys = [sign(m, arts, k, 5.4, (x, -0.1, -29.6)) for k, x in (("back", -32.6), ("home", 0.2), ("help", 32.0))]
    neck = geo.prism("neck", [(9, -40), (24, -36), (24, -10), (9, -6)], "x", -38, 38, m["white"], 1.5, 2)
    parts = [glass, back, *hair, edge, neck, *keys]
    for ob in [*parts, screen]:
        tilted(ob)
    return parts, screen


def arm(m):
    """Bracket that carries the panel, running on from the scanner unit."""
    side = [(-83, 329.7), (-83, 350.2), (-111, 350.2), (-138, 350.4), (-151, 346.6), (-159, 341.2), (-164, 335.6), (-155, 330.4), (-136, 328.9), (-110, 329.3)]
    ob = geo.prism("arm", rounded(side, 2.5, 3), "x", -209, -80, m["white"])
    geo.bevel(ob, 2.2, 3, 40)
    return [ob]


