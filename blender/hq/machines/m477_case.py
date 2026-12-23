"""M477fdw: the printer under the scanner. Side shells, deck with the two columns, front door, paper tray,
rear plate and rear door. Millimetres, x to the right seen from the front, -y to the front; sizes: m477.sources.md."""

import math

import geo
from machines import m477_art as A
from ports import plate, rounded

X = 207.0  # half width of the case
F, B = -238.0, 234.0  # faces of the front door and of the rear door
YB = 217.0  # rear face of the case
XL, XR = -149.0, 111.0  # walls of the output bay
YL, YR = -133.2, -67.0  # front of the left and of the right column
ROOF = 331.0  # where the scanner unit rests
DX0, DX1, DZ0, DZ1 = -166.5, 138.0, 20.0, 301.0  # rear door
SHELF = 307.0


def deck(y):
    return 277.0 + 0.105 * (y + 65)


def seam(y):
    return 246.5 + 0.118 * (y + 226)


def rr(x0, x1, y0, y1, r, seg=6):
    """Rounded rectangle; r = front right, rear right, rear left, front left."""
    return geo.rrect(x1 - x0, y1 - y0, r, seg, (x0 + x1) / 2, (y0 + y1) / 2)


def inset(x0, x1, y0, y1, r, i, seg=6):
    rs = r if isinstance(r, tuple) else (r,) * 4
    return rr(x0 + i, x1 - i, y0 + i, y1 - i, tuple(max(q - i, 0.3) for q in rs), seg)


def slab(name, box, r, mat, top=0.0, bottom=0.0, seg=8, arc=5, cap=(True, True)):
    """Upright block on a rounded plan, its rims rounded by `top` and `bottom`."""
    x0, x1, y0, y1, z0, z1 = box
    loops = [geo.xy(inset(x0, x1, y0, y1, r, i, seg), z0 + a) for i, a in (geo.edge_arc(bottom, arc) if bottom else [(0, 0)])]
    loops += [geo.xy(inset(x0, x1, y0, y1, r, i, seg), z1 - a) for i, a in (geo.edge_arc(top, arc)[::-1] if top else [(0, 0)])]
    return geo.loft(name, loops, mat, *cap)


def block(x0, x1, y0, y1, z0, z1, mat=None, r=0.0, name="c", seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def cuts(ob, *tools):
    for t in tools:
        geo.cut(ob, [t])
    return ob


def plate_xz(name, x0, x1, z0, z1, r, y0, y1, mat, bev=0.0, back=False):
    """Upright plate; `bev` rounds the edge of the face it shows (towards -y, or +y with `back`)."""
    s = 1 if not back else -1
    front, rear = (y0, y1) if not back else (y1, y0)
    e = geo.edge_arc(bev, 5) if bev else [(0, 0)]
    rs = r if isinstance(r, tuple) else (r,) * 4
    lp = [geo.xz(geo.rrect(x1 - x0 - 2 * i, z1 - z0 - 2 * i, tuple(max(q - i, 0.2) for q in rs), 5, (x0 + x1) / 2, (z0 + z1) / 2), front + s * a)
          for i, a in e]
    lp.append(geo.xz(geo.rrect(x1 - x0, z1 - z0, r, 5, (x0 + x1) / 2, (z0 + z1) / 2), rear))
    return geo.loft(name, lp, mat)


def hp_mark(name, x, z, r, y0, y1, mat, turn=1):
    """The HP mark as a disc with the letters cut out. `turn` = -1 for a face that looks to the rear."""
    n = 72
    disc = geo.prism(name, [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], "y", y0, y1, mat)

    def at(pts):
        return [(x + turn * r * u, z + r * v) for u, v in rounded(pts, 0.05, 3)]

    cuts(disc, geo.prism("c", at(A.H_OUT), "y", y0 - 1, y1 + 1, None), geo.prism("c", at(A.P_OUT), "y", y0 - 1, y1 + 1, None))
    return [disc, geo.prism(name, at(A.P_IN), "y", y0, y1, mat)]


# --- shells ----------------------------------------------------------------


def shell(m, arts):
    """Side covers with the rear corners, front frame and floor edge: one hollow moulding, 2.5 mm."""
    r = (1.5, 22, 22, 1.5)
    box = (-X, X, -209, YB)
    ob = slab("shell", (*box, 0, ROOF), r, m["white"], 0, 1.2, 7)
    cuts(ob, geo.loft("c", [geo.xy(inset(*box, r, 2.5, 7), z) for z in (-1, ROOF + 1)], None))
    # everything over the seam belongs to the deck moulding; the right column stands further back
    for s, y in ((-1, -116.8), (1, -49.8)):
        pts = rounded([(-300, seam(-300)), (y, seam(y)), (y, 400), (-300, 400)], 5, 4)
        cuts(ob, geo.prism("c", pts, "x", *((-260, 0) if s < 0 else (0, 260)), None))
    cuts(ob, block(-186, 180, -230, -200, 71, 239), block(-191, 191, -230, -200, 4.5, 66.5))
    cuts(ob, block(DX0 - 1.2, DX1 + 1.2, 206, 230, 10.5, 301.6, r=0), block(-152.8, 139.7, 206, 230, 299, 340))
    cuts(ob, block(-260, 260, -89, 139, -5, 16.5))  # the raised underside between the feet
    slots = []
    for i in range(11):
        y = -205.0 + 6.73 * i
        slots.append(block(X - 6, X + 4, y - 1.55, y + 1.55, 3.0, seam(y) - 1.6))
    geo.cut(ob, slots)
    # set-back frame that the front door and the paper tray close against
    neck = slab("neck", (-200, 200, -222, -208.6, 3, 246.2), (4, 1, 1, 4), m["white"], 0, 0, 3)
    cuts(neck, block(-197.5, 197.5, -219.5, -200, 5.5, 243.7), block(-186, 180, -230, -210, 71, 239), block(-191, 191, -230, -210, 6, 66.5))
    cuts(neck, block(-197.5, 197.5, -219.5, -200, 66.5, 71))
    out = [ob, neck]
    # behind the grille: cross bars every 20.9 mm, blind ends above and below, the dark inside
    for i in range(11):
        out.append(block(201.0, 203.6, -206.4, -130, 16.6 + 20.9 * i, 17.6 + 20.9 * i, m["white"], 0, "bar"))
    out.append(geo.prism("blind", [(-206.4, seam(-206.4) - 9), (-130, seam(-130) - 9), (-130, seam(-130) - 1), (-206.4, seam(-206.4) - 1)], "x", 201.6, 203.4, m["white"]))
    out.append(block(201.6, 203.4, -206.4, -130, 2, 17.2, m["white"], 0, "blind"))
    out.append(block(199.6, 200.4, -206.4, -129, 2, 246, m["black"], 0, "fill_grille"))
    # catch button of the front door, on the left side
    y, z = -175.4, 224.0
    cuts(ob, block(-X - 2, -X + 0.7, y - 11.2, y + 11.2, z - 12, z + 12, r=1.2))
    out.append(sign(m, arts, "toner", 8.6, (-X - 0.16, y, z), (0, -1, 0)))
    out.append(block(-X - 0.1, -X + 2, y - 10.5, y + 10.5, z - 11.3, z + 11.3, m["white"], 1.0, "catch"))
    out.append(block(-X + 0.5, -X + 2.4, y - 12.5, y + 12.5, z - 13, z + 13, m["black"], 0, "fill_catch"))
    out.append(slab("floor", (-203, 203, -216, 205, 17.5, 19.5), 6, m["white"]))
    for s, y in ((-1, -117), (1, -50)):  # the joint shows as a dark line
        out.append(block(min(s * 203.6, s * 204.2), max(s * 203.6, s * 204.2), y - 3, y + 3, 258, ROOF - 2, m["black"], 0, "fill_seam"))
    # behind the rounded lower edge of the deck, so that the joint is a groove and not a slit
    for x0, x1, y in ((-204.6, -203.5, -118), (203.5, 204.6, -51)):
        out.append(geo.prism("rebate", [(-208, seam(-208) - 4), (y, seam(y) - 4), (y, seam(y) + 6), (-208, seam(-208) + 6)], "x", x0, x1, m["white"]))
    # dark ground behind the gaps on both sides of the rear door
    for x in (DX0 - 1, DX1 + 1):
        out.append(block(x - 2, x + 2, YB - 5.4, YB - 4.6, 11, 301, m["black"], 0, "fill_reveal"))
    # closed top of the side covers, under the scanner unit
    for x0, x1, y0, r in ((-205.5, XL, -113, (0.3, 0.3, 20, 0.3)), (XR, 205.5, -47, (0.3, 20, 0.3, 0.3)), (XL + 0.1, XR - 0.1, 200, 0.3)):
        out.append(slab("roof", (x0, x1, y0, YB - 1.5, ROOF - 2, ROOF - 0.5), r, m["white"], 0, 0, 3))
    for q in ((-X + 2.2, XL - 2.2, YL + 2.2, -112), (XR + 2.2, X - 2.2, YR + 2.2, -46)):  # and of the columns
        out.append(block(*q, ROOF - 2, ROOF - 0.5, m["white"], 0, "roof"))
    for sx in (-1, 1):
        for y0, y1 in ((-205, -110), (150, 200)):
            out.append(slab("foot", (sx * 192 - 9, sx * 192 + 9, (y0 + y1) / 2 - 14, (y0 + y1) / 2 + 14, -0.6, 4), 3, m["black"], 0, 0.6, 3))
    return out


def upper(m):
    """Deck, lip and the two columns: the moulding round the output bay."""
    p = [(X, F + 14), (X, -40), (XR, -40), (XR, 5), (XL, 5), (XL, -106), (-X, -106), (-X, F + 14)]
    arc = [(sx * (X - 14 + 14 * math.cos(t)), F + 14 - 14 * math.sin(t))
           for sx, ts in ((-1, range(1, 8)), (1, range(7, 0, -1))) for t in [math.pi / 2 * q / 8 for q in ts]]  # fmt: skip
    plan = [*p, *arc[:7], (-X + 14, F), (X - 14, F), *arc[7:]]
    top = geo.loft("deck", [geo.xy(plan, lambda x, y: seam(y) + 0.5), geo.xy(plan, lambda x, y: deck(y))], m["white"])
    geo.bevel(top, 4.0, 5, 50)
    cuts(top, block(XR - 1, X + 20, -50.3, 40, 230, 300), block(-X - 20, XL + 1, -117.2, 40, 230, 300))  # flush with the side covers
    cuts(top, geo.prism("c", [(F + 3, 230), (-55, 230), (-55, deck(-55) - 3.0), (F + 3, deck(F + 3) - 3.8)], "x", -X + 60, X - 14, None))
    # the lip is a strip of its own: a groove with a step near each end
    path = [(x, -224 - 5.5 * t * t * (3 - 2 * t)) for i in range(9) for t in [i / 8] for x in [-191 + 14 * t]]
    path = [(-215, -224), *path, *[(-x, y) for x, y in path[::-1]], (215, -224)]
    strip = [(x, y - 0.4) for x, y in path] + [(x, y + 0.4) for x, y in path[::-1]]
    cuts(top, geo.prism("c", strip, "z", 258.6, 280, None))
    for s in (-1, 1):
        cuts(top, block(s * X - 1.2, s * X + 1.2, -224.4, -223.6, 235, 262))
    out = [top]

    def column(name, pts, y):
        ob = geo.loft(name, [geo.xy(pts, lambda x, y: deck(y) - 4.5), geo.xy(pts, ROOF - 0.4)], m["white"])
        out.append(ob)
        return ob

    def corner(cx, cy, r, a0, a1):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 6)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / 6))) for i in range(7)]

    w = 2.5
    left = [(-X, YL + 3), *corner(-X + 3, YL + 3, 3, 180, 270), *corner(XL - 9, YL + 9, 9, 270, 360), (XL, YB - 3), (XL - w, YB - 3),
            (XL - w, YL + 9), (XL - 9, YL + w), (-X + w, YL + w), (-X + w, -117.3), (-X, -117.3)]  # fmt: skip
    col = column("columnL", left, YL)
    right = [(X, -50.3), (X - w, -50.3), (X - w, YR + w), (XR + 9, YR + w), (XR + w, YR + 9), (XR + w, YB - 3), (XR, YB - 3),
             *corner(XR + 9, YR + 9, 9, 180, 270), *corner(X - 3, YR + 3, 3, 270, 360)]  # fmt: skip
    column("columnR", right, YR)
    # outline of the socket cover and the hole of the front USB socket
    ux, uz = -181.4, 308.1
    cuts(col, block(ux - 7.7, ux + 7.7, YL - 3, YL + 6, uz - 3.8, uz + 3.8))
    o = rounded([(-195.4, 340), (-194.6, 298), (-168.2, 298), (-167.4, 340)], 4, 4)
    i = rounded([(-194.9, 341), (-194.1, 298.5), (-168.7, 298.5), (-167.9, 341)], 3.6, 4)
    ring = geo.prism("c", o, "y", YL - 2, YL + 0.6, None)
    cuts(ring, geo.prism("c", i, "y", YL - 3, YL + 1.5, None))
    cuts(col, ring)
    # top of the paper path: a plate that runs to the rear windows; its thick front edge turns down round a black recess
    face = plate_xz("bayface", XL - 6, XR + 6, 276, SHELF, 0.3, 3, 9, m["white"], 2.5)
    r, x1, z1 = 9.0, 93.0, 303.4
    turn = [(x1 - r + r * math.cos(t), z1 - r + r * math.sin(t)) for t in (math.pi / 2 * i / 8 for i in range(9))]
    cuts(face, geo.prism("c", [(XL - 9, 270), (x1, 270), *turn, (XL - 9, z1)], "y", -2, 12, None))
    geo.bevel(face, 0.8, 3, 60)
    out += [face, block(XL - 0.5, XR + 0.5, 9, YB - 3, SHELF - 2.5, SHELF, m["white"], 0, "shelf")]
    for q in ((XL - 0.5, 97, 17, 18, 276, 304.5), (XL - 0.5, 97, 8.6, 17, 303.7, 304.4), (96, 97, 8.6, 17, 276, 304), (XL - 0.5, 97, 7, 17, 283, 284)):
        out.append(block(*q, m["black"], 0, "recess"))
    for x in (-118, -58, 10):  # flush slots, hardly visible
        out.append(block(x, x + 26, 16.8, 17.5, 296.0, 298.4, m["hair"], 0, "slot"))
    for x0, x1 in ((-1.5, 18.5), (89, XR - 1)):  # dark pillars beside the rear windows
        out.append(block(x0, x1, 192, 211, SHELF, ROOF - 3, m["dark"], 0.8, "pillar", 1))
    return out


def deck_signs(m, arts):
    s = math.hypot(1, 0.105)
    nfc = sign(m, arts, "nfc", 19.0, (-171.5, -199.5, deck(-199.5) + 0.07), up=(0, 1 / s, 0.105 / s))
    return [nfc, sign(m, arts, "usb", 4.4, (-181.4, YL - 0.06, 318.2))]


def usb_front(m):
    x, z, y = -181.4, 308.1, YL + 1.2
    out = [plate_ring("usb", 6.55, 2.55, 0.5, x, z, y, m["steel"]), block(x - 6.2, x + 6.2, y + 6, y + 7, z - 2.6, z + 2.6, m["black"], 0, "usbback")]
    out.append(block(x - 5.4, x + 5.4, y + 0.8, y + 7, z - 0.1, z + 1.7, m["tongue"], 0.2, "usbt", 1))
    for i in range(4):
        out.append(block(x - 4.0 + i * 2.5, x - 3.0 + i * 2.5, y + 1.4, y + 6.4, z - 0.35, z - 0.05, m["gold"], 0, "pin"))
    out.append(block(x - 8.6, x + 8.6, y + 0.6, y + 1.0, z + 2.9, z + 4.6, m["black"], 0, "fill_usb"))
    out.append(block(x - 8.6, x + 8.6, y + 0.6, y + 1.0, z - 4.6, z - 2.9, m["black"], 0, "fill_usb"))
    return out


def plate_ring(name, hw, hh, wall, x, z, y, mat, deep=6.5, r=0.6):
    """Thin drawn shell, open towards -y."""
    a, b = (geo.rrect(2 * (hw + q), 2 * (hh + q), r, 2, x, z) for q in (wall, 0))
    return geo.loft(name, [geo.xz(a, y + 1.5), geo.xz(a, y), geo.xz(b, y), geo.xz(b, y + deep)], mat, False, False)


def out_tray(m):
    """Output tray: dark plate lying in the deck, with the folded paper stop in the middle."""
    x0, x1, y0, y1 = -146.0, 89.0, -145.0, 8.0
    p = rr(x0, x1, y0, y1, (13, 1, 1, 13), 6)
    c = [(x0 + 1.2 + (x - x0) * (x1 - x0 - 2.4) / (x1 - x0), y0 + 1.2 + (y - y0) * (y1 - y0 - 1.2) / (y1 - y0)) for x, y in p]
    ob = geo.loft("outtray", [geo.xy(p, lambda x, y: deck(y) - 1.5), geo.xy(p, lambda x, y: deck(y) + 6.6), geo.xy(c, lambda x, y: deck(y) + 7.8)], m["dark"])
    for x in (-76, 14.6):
        cuts(ob, geo.prism("c", [(-150, deck(-150) + 1.5), (-73, deck(-73) + 1.5), (-73, 300), (-150, 300)], "x", x - 0.45, x + 0.45, None))
    cuts(ob, geo.prism("c", [(-73.6, deck(-73) + 6.3), (-72.6, deck(-73) + 6.3), (-72.6, 300), (-73.6, 300)], "x", -75.4, 14, None))
    dots = [geo.cylinder("dot", 1.1, deck(-132) + 7, deck(-132) + 8.4, "z", m["dark"], (x, -132), 10, 0.4) for x in (-46, -38.6, -23, -15.7)]
    return [ob, *dots]


# --- what opens ------------------------------------------------------------


def front_door(m, arts):
    z0, z1, yb = 67.8, 243.4, -222.5
    r = (14, 0.6, 0.6, 14)
    ob = slab("door", (-X, X, F, yb, z0, z1), r, m["door"], 1.4, 1.0, 8)
    cuts(ob, geo.loft("c", [geo.xy(rr(-X + 2.5, X - 2.5, F + 2.5, yb + 4, (11.5, 0.4, 0.4, 11.5), 8), z) for z in (z0 + 2.5, z1 - 2.5)], None))
    # sunk name plate
    cuts(ob, plate_xz("c", -149.0, -73.6, 77.4, 90.4, 1.6, F - 3, F + 0.55, None))
    bx, bz = 162.4, 207.0
    cuts(ob, plate_xz("c", bx - 14.2, bx + 14.2, bz - 6.6, bz + 6.6, 2.8, F - 3, F + 6, None))
    out = [ob]
    out += hp_mark("mark", -3.5, 176.1, 16.0, F - 0.45, F + 1, m["gloss"])
    # inner side: frame that closes the case, with ribs
    liner = plate_xz("liner", -184, 138, 73, 237, 3, -222.2, -212.5, m["white"], 0, True)
    cuts(liner, plate_xz("c", -181.5, 135.5, 75.5, 234.5, 2, -230, -214.6, None))
    out.append(liner)
    for x in (-120, -60, 0, 60, 120):
        out.append(block(x - 0.9, x + 0.9, -222, -211.4, 168, 230, m["white"], 0.3, "rib", 1))
    for z in (166, 198):
        out.append(block(-178, 134, -213, -211.6, z, z + 1.6, m["white"], 0.3, "rib", 1))
    # black field with the two labels: read from the front once the door lies open
    out.append(block(-162, 106, -212.8, -211.9, 76, 160, m["black"], 0, "labelfield"))
    out.append(geo.decal("d_label", 256, 78, (-28, -211.84, 118), (1, 0, 0), (0, 0, -1), m["print"], arts["label"][0]))
    k = arts["name"][1]
    out.append(geo.decal("d_name", 71.4, 71.4 / k, (-111.2, F + 0.45, 84.5 + 0.0), (1, 0, 0), (0, 0, 1), m["decal"], arts["name"][0]))
    out.append(sign(m, arts, "one", 15.4, (162.4, F - 0.06, 85.2)))
    return out


def power_button(m, arts):
    """The button sits on the printer; the door has a window for it (960062392232/05)."""
    x, z = 162.4, 207.0
    out = [plate_xz("power", x - 13.7, x + 13.7, z - 6.1, z + 6.1, 2.4, F - 0.5, F + 14, m["white"], 0.7)]
    out.append(plate_xz("powerbase", x - 20, x + 17.4, z - 17, z + 17, 2, F + 13, F + 28, m["white"], 0.8))
    return [*out, sign(m, arts, "power", 6.0, (171.4, F - 0.56, 207.0))]


def sign(m, arts, key, h, at, right=(1, 0, 0), up=(0, 0, 1)):
    rect, asp = arts[key]
    return geo.decal("d_" + key, h * asp, h, at, right, up, m["decal"], rect)


def paper_tray(m, arts):
    z0, z1, yb = 5.0, 66.4, -222.5
    r = (14, 0.6, 0.6, 14)
    ob = slab("tray", (-X, X, F, yb, z0, z1), r, m["white"], 1.0, 5.0, 8, 4)
    cuts(ob, geo.loft("c", [geo.xy(rr(-X + 3, X - 3, F + 2.5, yb + 4, (11.5, 0.4, 0.4, 11.5), 8), z) for z in (z0 + 4, z1 - 2.5)], None))
    # the grip: a pocket that slopes back upwards, with its own walls
    x0, x1, h0, h1 = -157.6, -65.8, 12.2, 40.6

    def ring(i, y, lift=0.0):
        return geo.xz(geo.rrect(x1 - x0 - 2 * i, h1 - h0 - i - lift, (6, 1.2, 1.2, 6), 5, (x0 + x1) / 2, (h0 + h1 + i + lift) / 2 - i * 0.0), y)

    cuts(ob, geo.loft("c", [ring(0, F - 2), ring(0, F + 5)], None))
    pocket = [ring(-1.5, F + 2.45), ring(0, F + 2.45), ring(0, F + 0.8), ring(0.4, F + 0.5), ring(3, F + 6, 6), ring(5, F + 13, 16), ring(6, F + 14.5, 22)]
    out = [ob, geo.loft("grip", pocket[1:], m["white"], False, True)]
    # the cassette behind the front
    out += cassette(m)
    out.append(sign(m, arts, "two", 15.4, (164.6, F - 0.06, 23.6)))
    return out


def cassette(m):
    """Tray 2 behind its front: 256 x 290 mm, lifting plate, side guides and length stop with its blue catch."""
    x0, x1, y0, y1 = -128, 128, -222.4, 68
    box = slab("cassette", (x0, x1, y0, y1, 21, 58), 4, m["white"], 0, 0, 3)
    cuts(box, geo.loft("c", [geo.xy(rr(x0 + 2.5, x1 - 2.5, y0 + 2.5, y1 - 2.5, 3, 3), z) for z in (23.5, 70)], None))
    cuts(box, block(x0 - 5, x1 + 5, -190, 40, 52, 70))
    out = [box]
    out.append(geo.prism("lift", [(-104, 52), (-104, 6), (-46, -8), (-46, -30), (46, -30), (46, -8), (104, 6), (104, 52)], "z", 30, 31, m["plate"]))
    out.append(block(-108, 108, -34, -8, 25, 27, m["plate"], 0, "lift"))
    for s in (-1, 1):
        out.append(block(s * 54 - 1, s * 54 + 1, -100, 30, 24, 54, m["plate"], 0.4, "paperguide", 1))
        out.append(block(min(s * 54, s * 28), max(s * 54, s * 28), -98, -50, 24, 25.6, m["plate"], 0, "guidefoot"))
        out.append(block(s * 26 - 1, s * 26 + 1, -218, -44, 23.4, 27, m["white"], 0, "rail"))
        for y in (-100, -160):
            out.append(block(min(s * 30, s * 125), max(s * 30, s * 125), y - 0.8, y + 0.8, 23.4, 27, m["white"], 0, "rail"))
    out.append(block(-19, 19, -72, -46, 24, 30, m["plate"], 0.8, "stop", 1))
    out.append(block(-15, 15, -50, -47, 29, 52, m["plate"], 0.6, "stop", 1))
    out.append(block(-14, 14, -76, -70, 27, 36, m["blue"], 1, "catchblue", 1))
    out.append(block(-59.5, -55, -70, -50, 36, 52, m["blue"], 1, "catchblue", 1))
    return out


def rear_plate(m, arts):
    x0, x1, z0, z1 = -152.3, 139.3, 299.6, ROOF - 0.4
    ob = plate_xz("rearplate", x0, x1, z0, z1, 0.5, YB - 2.5, YB, m["white"])
    for a, b in ((20.4, 86.0), (-71.2, -3.6)):
        cuts(ob, plate_xz("c", a, b, 306.2, 327.3, 2.6, YB - 8, YB + 3, None))
    return [ob, sign(m, arts, "line", 13, (-140.5, YB + 0.06, 315), (-1, 0, 0))]


def rear_door(m, arts):
    """Rear door of the duplex model: deep moulding with a sloped top; its inside is an estimate."""
    x0, x1 = DX0, DX1
    side = [(YB - 4, DZ0), (B - 1.4, DZ0), (B, DZ0 + 1.4), (B, 288), (B - 6.5, DZ1 - 1.2), (B - 8, DZ1), (YB - 4, DZ1)]
    ob = geo.prism("reardoor", side, "x", x0, x1, m["white"])
    geo.bevel(ob, 1.6, 4, 25)
    inner = [(YB - 9, DZ0 + 2.5), (B - 2.5, DZ0 + 2.5), (B - 2.5, 287), (B - 8.5, DZ1 - 2.6), (YB - 9, DZ1 - 2.6)]
    cuts(ob, geo.prism("c", inner, "x", x0 + 2.5, x1 - 2.5, None))
    hx0, hx1, h0, h1 = -53.8, 25.2, 246.8, 272.2

    def ring(i, y, lift=0.0):
        return geo.xz(geo.rrect(hx1 - hx0 - 2 * i, h1 - h0 - i - lift, (3, 1, 1, 3), 3, (hx0 + hx1) / 2, (h0 + h1 + i + lift) / 2), y)

    cuts(ob, geo.loft("c", [ring(0, B - 6), ring(0, B + 3)], None))
    out = [ob, geo.loft("grip", [ring(0, B - 2.4), ring(0, B - 0.6), ring(0.4, B - 0.4), ring(2, B - 5, 3), ring(3.5, B - 10, 10), ring(4, B - 11, 14)], m["white"], False, True)]
    # printed relief on a round face: the rim of a square one would show in the far version's bake
    disc = [(46.5 * math.cos(math.tau * i / 48), 46.5 * math.sin(math.tau * i / 48)) for i in range(48)]
    out.append(plate("d_bighp", disc, -14.2, 151.2, B + 0.06, m["decal"], arts["bighp"][0], (94, 94)))
    # duplex path on the inside: curved ribs between two cross walls
    for i in range(9):
        x = -146 + i * 33
        out.append(geo.prism("guide", [(B - 3, 60), (B - 3, 240), (212, 236), (209, 200), (209, 100), (212, 64)], "x", x - 0.8, x + 0.8, m["dark"]))
    out.append(sign(m, arts, "jam", 9.0, (-14.2, B + 0.06, 281.0), (-1, 0, 0)))
    return out


def base_strip(m):
    """Fixed strip under the rear door."""
    return [geo.prism("strip", [(204, 3), (B - 6, 3), (B - 3, 8), (B - 3, 18.2), (204, 18.2)], "x", DX0 + 0.5, DX1 - 0.5, m["white"], 1.2, 2)]


