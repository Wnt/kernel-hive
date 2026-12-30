"""23-inch Apple Cinema HD Display of 2002 in clear acrylic (Apple Display Connector) and Apple's DVI to ADC Adapter, for any
machine that uses them. Origin of the display: middle of the front edge of its two feet, desk z = 0, front -Y, millimetres.

What a machine does with it: `cinema23_art.SWATCH` into its plain colours, `cinema23_art.prints(solid, decal)` into its atlases,
`arts["c23"] = cinema23_art.glass(a, outline())`, `m |= materials(a)`; then `display(m, arts)` gives (parts, glass), `far` and
`far_clear` the far version, `adapter(m, arts)` the white box. Needs m: sheet, decal, screen and the swatch colours.
Other modules it needs: cinema23_art, g4_art, g4cube_art, g4cube_glass, g4cube_live.

MEASURED  614 x 488 x 185 mm, picture 495.4 x 309.6 mm (Apple's specification).
SCALED    front from a photo, rear from the drawing in Apple's service manual, both squared up by their known corners.
ESTIMATE  lean of 12 degrees, depth of the steps of the shell.
It is drawn upright in x, d (depth) and v (up along the panel), then leaned back.
"""

import math

import geo
import pipeline as pl
import ports

from machines.shared import cinema23_art as ca
from machines.g4cube import glass as gl
from machines.g4cube.live import power_mark

TILT = 12.0
W, L = 614.0, 488.0
CV = 281.0  # middle of picture, bezel and cover
BW, BH = 593.0, 406.0
RAST = (495.4, 309.6)
ARCH = 65.0  # underside between the feet
RIM = 24.0  # depth of the clear front with its feet
BACK = 48.0
COVER = 44.5
HINGE_V = CV - 119.0
CORD_V = CV - 157.0
USB_X, USB_V = 189.0, CV - 113.0
REACH = 184.0  # the rear foot stands here


def materials(a):
    x = pl.material("c23clear", "#ffffff", 0.05, tex=f"{a}/cinema23_glass.png", blend=True)
    x.use_backface_culling = True
    return {"c23clear": x}


def lean(o):
    return geo.move(o, (0, 0, 0), (-TILT, 0, 0))


def point(x, d, v):
    """A point of the panel after leaning back."""
    t = math.radians(TILT)
    return geo.Vector((x, d * math.cos(t) + v * math.sin(t), v * math.cos(t) - d * math.sin(t)))


def _corners(pts, seg):
    """Polygon with a radius of its own at every corner: (x, v, r)."""
    out = []
    for i, (x, v, r) in enumerate(pts):
        tri = [pts[i - 1][:2], (x, v), pts[(i + 1) % len(pts)][:2]]
        out += ports.rounded(tri, r, seg)[seg + 1 : 2 * (seg + 1)]
    return out


def outline(seg=5):
    half = [(231, 0, 17), (209, ARCH, 24)]
    pts = [
        (W / 2, 0, 17),
        (W / 2, L, 27),
        (-W / 2, L, 27),
        (-W / 2, 0, 17),
        *[(-x, v, r) for x, v, r in half],
        *half[::-1],
    ]
    return _corners(pts, seg)


def loop(w, h, r, d, cv=CV, seg=5):
    return geo.xz(geo.rrect(w, h, r, seg, 0, cv), d)


def pill(name, m, w, h, x, v, d, mat, rim=2.4):
    """Raised stadium trim round an opening of the rear shell."""

    def s(i):
        return geo.rrect(w + 2 * i, h + 2 * i, (h + 2 * i) / 2 - 0.01, 5, x, v)

    rings = ((rim, d - 0.4), (rim * 0.8, d + 1.2), (rim * 0.3, d + 1.4), (0, d + 0.3))
    return geo.loft(name, [geo.xz(s(i), y) for i, y in rings], mat, False, False)


def clear(ob, uv, field, at, limit=160.0):
    """Drawn acrylic on the faces that look forward or back, plain tones on the cut edges."""
    lay = pl.layer(ob.data, "art").data
    for p in ob.data.polygons:
        tone = uv["edge" if p.area < limit else "soft"]
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = gl.put(uv[field], *at(c)) if abs(p.normal.y) > 0.6 else tone
    return ob


def frame(m, uv, seg=5):
    """Clear front in one piece: a margin round the bezel and two feet in the same plane."""
    ob = geo.prism("display_frame", outline(seg), "y", 0.0, RIM, m["c23clear"], 1.6, 2 if seg > 2 else 1)
    geo.cut(ob, [geo.prism("s", geo.rrect(BW + 1.0, BH + 1.0, 21.5, seg, 0, CV), "y", -5, 40, None)])
    return clear(ob, uv, "frame", lambda c: (0.5 + c.x / ca.FRAME[0], c.z / ca.FRAME[1]))


def shell(m, uv, seg=5):
    """Clear rear shell over the silver cover, open where the hinge stands."""
    h, cv = L - ARCH, (L + ARCH) / 2
    steps = ((0, RIM - 0.2), (1.0, 31.0), (6.0, 40.0), (16.0, 45.6), (30.0, BACK))
    ob = geo.loft(
        "display_shell",
        [loop(W - 2 * i, h - 2 * i, max(27 - i * 0.5, 8), d, cv, seg) for i, d in steps],
        m["c23clear"],
        False,
        True,
    )
    if seg > 2:
        geo.cut(ob, [geo.prism("s", geo.rrect(94, 40, 6, 4, 0, HINGE_V), "y", 30, 60, None)])
    return clear(ob, uv, "shell", lambda c: (0.5 - c.x / ca.SHELL[0], (c.z - ARCH) / ca.SHELL[1]))


def front(m, arts):
    q = [
        (BW, BH, 21, 22.0),
        (BW, BH, 21, 2.6),
        (BW - 1, BH - 1, 20.5, 1.9),
        (BW - 9, BH - 9, 17, 1.9),
        (BW - 9.4, BH - 9.4, 16.8, 2.7),
        (BW - 10.6, BH - 10.6, 16.2, 2.7),
        (BW - 11, BH - 11, 16, 1.7),
    ]
    ow, oh = RAST[0] + 5.0, RAST[1] + 5.0
    rings = [loop(w, h, r, d) for w, h, r, d in q]
    out = [
        geo.loft("display_line", rings[3:], m["c_line"], False, False),
        geo.loft("display_rim", rings[:4], m["c_white"], False, False),
    ]
    out.append(geo.loft("display_bezel", [rings[-1], loop(ow + 8, oh + 8, 3.4, 1.7)], m["c_white"], False, False))
    lip = [
        loop(ow + 8 - 2 * i, oh + 8 - 2 * i, 3.4 - i * 0.6, d)
        for i, d in ((0, 1.7), (0.7, 1.0), (1.8, 1.0), (4.0, 6.0))
    ]
    out.append(geo.loft("display_lip", lip, m["c_lip"], False, False))
    for o in out:
        if sum(p.normal.y * p.area for p in o.data.polygons) > 0:
            o.data.flip_normals()  # it faces the viewer
    glass, edge = geo.crt_glass(ow + 1, oh + 1, 0, 5.4, CV, RAST, m["screen"], m["c_mask"])
    out.append(edge)
    for name, x, v, h in (("c_apple", 0, CV - 176, 15.6), ("c_sun", -245, CV - 183, 9.0)):
        out.append(
            geo.decal("d_" + name, h * arts[name][1], h, (x, 1.55, v), (1, 0, 0), (0, 0, 1), m["decal"], arts[name][0])
        )
    out += power_mark("display_powerlamp", m["c_mark"], 245, CV - 183, "y", 1.5, 1.8, 1.0)
    return out, glass


def screw(m, x, v, d, big):
    """Hexagon socket screw in its clear well; the lower row lies flush."""
    c, r = ports.circle, 6.6 if big else 4.2
    ring = [
        (c(r + 1.6, 12), d - 2),
        (c(r + 1.6, 12), d + 0.4),
        (c(r + 0.8, 12), d + 0.9),
        (c(r, 12), d + 0.3),
        (c(r, 12), d - 2),
    ]
    head = [
        (c(r - 1.6, 12), d - 2),
        (c(r - 1.6, 12), d + 0.1),
        (c(r - 2.2, 12), d + 0.5),
        (c(1.8, 12), d + 0.5),
        (c(1.7, 12), d - 1),
    ]
    return [
        ports.turned("display_screwring", ring, m["c_lip"], x, v),
        ports.turned("display_screw", head, m["c_metal"], x, v),
        ports.plate("display_screwhex", c(1.8, 6), x, v, d - 0.8, m["c_dark"]),
    ]


def rear(m, arts):
    q = [
        (BW - 3, BH - 3, 20, 20.0),
        (BW - 3, BH - 3, 20, 28.0),
        (BW - 8, BH - 8, 20, 35.0),
        (BW - 20, BH - 20, 18, 40.0),
        (BW - 38, BH - 38, 14, COVER - 1),
        (BW - 62, BH - 62, 10, COVER),
    ]
    cover = geo.loft("display_cover", [loop(w, h, r, d) for w, h, r, d in q], m["c_case"], False, True)
    geo.cut(cover, [geo.prism("s", geo.rrect(92, 38, 5, 4, 0, HINGE_V), "y", 24, 60, None)], m["c_well"])
    out = [cover]
    for s in (-1, 1):  # four perforated grilles, each in a clear trim that reaches through the shell
        for v in (CV + 145, CORD_V + 1):
            x = s * 137.0
            out.append(
                ports.plate(
                    "display_vent",
                    geo.rrect(228, 21, 10.4, 6),
                    x,
                    v,
                    BACK + 0.15,
                    m["sheet"],
                    arts["c_vent"][0],
                    (228, 21),
                )
            )
            out.append(pill("display_trim", m, 228, 21, x, v, BACK, m["c_lip"], 3.0))
    back = ((-1, 0, 0), (0, 0, 1))
    out.append(
        geo.decal(
            "d_dapple",
            66 * arts["c_applerear"][1],
            66,
            (0, BACK + 0.2, CV + 17),
            *back,
            m["decal"],
            arts["c_applerear"][0],
        )
    )
    out.append(ports.plate("display_usbbed", geo.rrect(36, 13, 6.4, 6), USB_X, USB_V, BACK + 0.6, m["c_white"]))
    out.append(pill("display_trim", m, 36, 13, USB_X, USB_V, BACK, m["c_lip"], 1.8))
    for s in (-1, 1):
        x = USB_X + s * 8.4
        a, b = geo.rrect(13.6, 6.2, 0.6, 2), geo.rrect(12.4, 5.1, 0.3, 2)
        out.append(
            ports.turned(
                "display_usb",
                [(a, BACK + 0.6), (a, BACK + 1.2), (b, BACK + 1.2), (b, BACK - 5)],
                m["c_metal"],
                x,
                USB_V,
            )
        )
        out.append(ports.plate("display_usbin", b, x, USB_V, BACK + 0.8, m["c_dark"]))
        out.append(geo.box("display_usbt", (11.0, 0.9, 1.8), (x, BACK + 0.6, USB_V + 0.2), m["c_white"], 0))
    out.append(
        geo.prism(
            "display_grommet", geo.rrect(38, 18, 8.9, 6, 0, CORD_V), "y", BACK - 1, BACK + 1.4, m["c_hinge"], 0.8, 2
        )
    )
    out.append(geo.cylinder("display_boot", 5.4, BACK, BACK + 13, "y", m["c_cord"], (0, CORD_V), 12, 1.0))
    for x, v in [(x, CV + 193) for x in (-209, 0, 209)] + [(s * 289, CV + v) for s in (-1, 1) for v in (144, -7, -171)]:
        out += screw(m, x, v, 43.0 if abs(x) < 280 else 39.5, True)
    for x in (-212, 0, 212):
        out += screw(m, x, CV - 202, 42.0, False)
    out.append(geo.cylinder("display_hinge", 14.0, -43, 43, "x", m["c_hinge"], (BACK - 3.0, HINGE_V), 28, 1.2))
    for s in (-1, 1):
        a, b = sorted((s * 30.0, s * 30.7))
        out.append(geo.cylinder("display_hingeline", 14.06, a, b, "x", m["c_well"], (BACK - 3.0, HINGE_V), 28))
    return out


def rear_foot(m, uv, far=False):
    """Clear foot on the hinge, with its long opening; built in the frame of the desk."""
    top, end = point(0, BACK + 4, HINGE_V + 6), geo.Vector((0, REACH, 1.0))
    ln = (end - top).length
    ang = math.degrees(math.atan2(end.y - top.y, top.z - end.z))
    n = 2 if far else 4
    q = _corners([(52, -6, 7), (53.5, ln, 9), (-53.5, ln, 9), (-52, -6, 7)], n)
    ob = geo.prism("display_foot", [(x, -v) for x, v in q], "y", 0, 9.0, m["c23clear"], 1.4, 1 if far else 2)
    geo.cut(ob, [geo.prism("s", geo.rrect(26, 114, 12.9, 3 if far else 6, 0, -(ln - 88)), "y", -5, 15, None)])
    clear(ob, uv, "leg", lambda c: (0.5 + c.x / ca.LEG[0], 1 + (c.z - 6) / (ln + 6)))
    parts, c = [ob], ports.circle
    for x in () if far else (-20, 0, 20):
        parts.insert(
            0,
            ports.turned(
                "display_footscrew",
                [(c(5.2, 16), 8.6), (c(5.2, 16), 10.0), (c(2.2, 16), 10.0), (c(1.8, 16), 9.0)],
                m["c_metal"],
                x,
                -9,
                False,
                True,
            ),
        )
    for o in parts:
        geo.move(o, top, (ang, 0, 0))
        flat(o)
    return parts


def flat(o):
    for v in o.data.vertices:
        v.co.z = max(v.co.z, 0.0)
    return o


def display(m, arts):
    """(parts, glass); the clear parts come last, so that they are drawn over the rest."""
    fr, glass = front(m, arts)
    parts = fr + rear(m, arts)
    see = [shell(m, arts["c23"]), frame(m, arts["c23"])]
    for o in [*parts, *see, glass]:
        lean(o)
    return [*parts, *rear_foot(m, arts["c23"]), see[0], flat(see[1])], glass


def usb_at(k):
    """Where a plug sits in the display: 0 is the outer port."""
    return USB_X + (8.4 if k == 0 else -8.4), BACK + 1.4, USB_V


def cord_at(out=13.0):
    """The captive lead leaves the display here."""
    return point(0, BACK + out, CORD_V)


def far(m, k):
    return [
        lean(
            geo.loft(
                "f", [loop(BW, BH, 21, d, CV, 2) for d in (1.8, 28.0)] + [loop(BW - 40, BH - 40, 14, COVER, CV, 2)], k
            )
        )
    ]


def far_clear(m, arts):
    """Clear frame and rear foot for the far version."""
    return [flat(lean(frame(m, arts["c23"], 2))), *rear_foot(m, arts["c23"], True)]


# --- DVI to ADC Adapter, A1006 (2002) ---------------------------------------------
# SCALED from photos of one taken apart, by the keyboard beside it: 134 x 134 x 40 mm. Socket and lead on the front, mains inlet on the
# left side. ESTIMATE: how far the inlet lies from the corner.

BOX = (134.0, 134.0, 40.0)
SOCKET_X, LEAD_X, SEAM = 25.0, -28.0, 18.0
INLET = 30.0  # its place along the left side, from the middle to the front


def adapter(m, arts):
    w, d, h = BOX
    steps = (
        (9, 0),
        (3.2, 1.6),
        (0.6, 5.5),
        (0, 9),
        (0, SEAM - 0.25),
        (0.35, SEAM),
        (0, SEAM + 0.25),
        (0, h - 9),
        (0.6, h - 5.5),
        (3.2, h - 1.6),
        (9, h),
    )
    body = geo.loft(
        "adapter_box",
        [geo.xy(geo.rrect(w - 2 * i, d - 2 * i, max(16 - i * 0.6, 6), 6), z) for i, z in steps],
        m["c_white"],
    )
    f = -d / 2
    geo.cut(
        body,
        [
            geo.prism("c", geo.rrect(44, 15, 3.4, 4, SOCKET_X, SEAM), "y", f - 2, f + 8, None),
            geo.cylinder("c", 7.0, f - 2, f + 6, "y", None, (LEAD_X, SEAM), 20),
        ],
        m["c_lip"],
    )
    geo.cut(
        body,
        [geo.prism("c", geo.rrect(17, 17, 4, 4, -INLET, SEAM + 1), "x", -w / 2 - 2, -w / 2 + 9, None)],
        m["c_line"],
    )
    out = [body]
    sock = geo.loft(
        "adapter_shell",
        [
            geo.xz(geo.rrect(28 - 2 * i, 9.6 - 2 * i, 3.4 - i * 0.8, 4, SOCKET_X, SEAM), y)
            for i, y in ((0, f + 8), (0, f + 3), (0.9, f + 3), (0.9, f + 7))
        ],
        m["c_metal"],
        False,
        False,
    )
    face = geo.decal(
        "adapter_adc", 25, 8, (SOCKET_X, f + 4.0, SEAM), (1, 0, 0), (0, 0, 1), m["sheet"], arts["c_adc"][0]
    )
    out += [sock, face]
    for s in (-1, 1):
        out.append(geo.box("adapter_wing", (4, 3, 6), (SOCKET_X + s * 17.4, f + 5, SEAM - 3), m["c_metal"], 0.5, 1))
    out.append(
        geo.cylinder("adapter_post", 4.2, -w / 2 + 0.5, -w / 2 + 10, "x", m["c_metal"], (-INLET, SEAM + 1), 16, 0.6)
    )
    n = 46.0
    out.append(
        geo.decal(
            "d_adaptertop",
            n * arts["c_appletop"][1],
            n,
            (0, 0, h + 0.08),
            (1, 0, 0),
            (0, 1, 0),
            m["decal"],
            arts["c_appletop"][0],
        )
    )
    out.append(
        geo.decal("d_adapterlabel", 102, 96, (0, 0, -0.08), (-1, 0, 0), (0, 1, 0), m["sheet"], arts["c_label"][0])
    )
    return out


def adc_plug(m):
    """Plug of the display's lead, contacts to +Y at y = 0; the cord leaves at y = -44."""
    s = [
        (41, 15, 6.4, 0.5),
        (42, 16, 7.2, -1.5),
        (42, 16, 7.2, -17),
        (36, 15, 7.0, -23),
        (17, 13, 6.0, -28),
        (12, 12, 5.8, -30),
        (9.4, 9.4, 4.6, -44),
    ]
    hood = geo.loft("p_adc", [geo.xz(geo.rrect(w, h, r, 3), y) for w, h, r, y in s], m["c_white"])
    return [hood, geo.box("p_adcn", (25.5, 5, 7.4), (0, 2.5, -3.7), m["c_metal"], 0.8, 1)]


def far_adapter(k):
    w, d, h = BOX
    return [
        geo.loft(
            "f", [geo.xy(geo.rrect(w - 2 * i, d - 2 * i, 14, 2), z) for i, z in ((3, 0), (0, 8), (0, h - 8), (6, h))], k
        )
    ]
