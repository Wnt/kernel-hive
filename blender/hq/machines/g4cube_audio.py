"""Loudspeakers, digital amplifier and power adapter of the Power Mac G4 Cube, each round its own origin (desk z = 0,
front -Y, millimetres). Shapes SCALED from photos against the Cube; the adapter's scale comes from its mains inlet."""

import math

import geo
import pipeline as pl
import ports

from machines import g4cube_glass as gl

BALL, CZ, TILT = 46.0, 42.4, -18.0
SPEAKER_CORD = (0.0, 43.0, 20.0)
AMP = (36.0, 70.0, 16.0)
AMP_REAR = (0.0, AMP[1] / 2 + 5.0, 8.0)
BRICK = (112.0, 153.5, 38.0)


def _rings(prof, n):
    return [[(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)) for i in range(n)] for r, y in prof]


def _turn(name, prof, mat, n=28, cap0=False, cap1=False):
    """Body of revolution round the speaker's axis: (radius, y)."""
    return geo.loft(name, _rings(prof, n), mat, cap0, cap1)


def _field(ob, rect, prof):
    """Drawn acrylic on a body of revolution: x runs once round, y down the section `prof` of (radius, y)."""
    lay = pl.layer(ob.data, "art").data
    run = [0.0]
    for a, b in zip(prof, prof[1:], strict=False):
        run.append(run[-1] + math.dist(a, b))
    for p in ob.data.polygons:
        mid = math.degrees(math.atan2(p.center.z, p.center.x)) % 360
        for li in p.loop_indices:
            v = ob.data.vertices[ob.data.loops[li].vertex_index].co
            r = math.hypot(v.x, v.z)
            i = min(range(len(prof)), key=lambda q: math.dist(prof[q], (r, v.y)))
            t = mid + (math.degrees(math.atan2(v.z, v.x)) - mid + 180) % 360 - 180 if r > 1 else mid
            lay[li].uv = gl.put(rect, t / 360, 1 - run[i] / run[-1])
    return ob


def speaker(m, arts, side):
    """Clear ball with an open front; the driver sits at the bottom of a funnel behind three wire rings."""
    ball = []
    for i in range(12):
        t = math.radians(4 + (126 - 4) * i / 11)
        ball.append((BALL * math.sin(t), BALL * math.cos(t)))
    ball.reverse()  # from the open rim to the back
    uv = arts["glass"]
    shell = geo.loft("speaker_ball", _rings(ball, 48), m["sclear"], False, True)
    r0, y0 = ball[0]
    out = sum(p.normal.dot(p.center) * p.area for p in shell.data.polygons)
    if out < 0:
        shell.data.flip_normals()
    geo.shade(shell, math.radians(60))
    _field(shell, uv["ball"], ball)
    lip = [(r0, y0), (r0 - 1.0, y0 - 1.6), (r0 - 2.6, y0 - 1.8), (r0 - 4.0, y0 - 0.6), (32.0, -21.0), (29.6, -14.0)]
    cup = _field(geo.loft("speaker_cup", _rings(lip, 48), m["sclear"], False, False), uv["cup"], lip)
    if sum(p.normal.y * p.area for p in cup.data.polygons) > 0:
        cup.data.flip_normals()  # it looks forward
    parts = []
    parts.append(_turn("speaker_ring", [(29.6, -12.0), (29.6, -14.2), (28.4, -15.0), (26.8, -14.6), (26.4, -12.0)], m["ring"], 48))
    parts.append(_turn("speaker_surround", [(26.6, -13.6), (24.4, -15.2), (21.5, -14.6), (18.6, -11.0), (16.4, -10.4)], m["cone"], 48))
    parts.append(_turn("speaker_dome", [(16.8, -10.6), (15.6, -13.0), (12.0, -15.0), (7.0, -16.3), (2.0, -16.8)], m["steel"], 36, False, True))
    back = [(29.0, -12.0), (29.0, -8.0), (24.0, 2.0), (17.0, 6.0), (17.0, 17.0), (15.8, 18.0)]
    parts.append(_turn("speaker_motor", back, m["metal"], 24, False, True))
    for k in range(3):  # three rings of wire guard the dome
        t = math.radians(90 + 120 * k)
        cx, cz = 13.6 * math.cos(t), 13.6 * math.sin(t)
        loops = []
        for i in range(28):
            q = 2 * math.pi * i / 28
            loops.append([(cx + (12.4 + 0.75 * math.cos(w)) * math.cos(q), -18.2 + 0.75 * math.sin(w), cz + (12.4 + 0.75 * math.cos(w)) * math.sin(q)) for w in (0, 2.1, 4.2)])
        wire = geo.loft("speaker_guard", loops, m["steel"], closed=True)
        geo.shade(wire, math.radians(130))
        parts.append(wire)
    parts += [cup, shell]
    for o in parts:
        geo.move(o, (0, 0, CZ), (TILT, 0, 8.0 * side))
    for v in shell.data.vertices:  # flattened where it stands
        v.co.z = max(v.co.z, 0.5)
    foot = geo.cylinder("speaker_foot", 17.5, 0.0, 1.4, "z", m["sclear"], (0, 0), 28, 0.4)
    parts.insert(-2, gl.toned(foot, uv, 500))
    parts.insert(0, geo.cylinder("speaker_boot", 3.0, 34, 46, "y", m["cord"], (0, 20), 10, 0.4))
    return parts


def far_speaker(k, side):
    """Driver alone, with a flat front so that the bake looks straight at it; the clear ball is in `far_ball`."""
    ob = _turn("f", [(29.6, -19.2), (29.6, -8.0), (17.0, 6.0), (16.0, 18.0)], k, 16, True, True)
    return [geo.move(ob, (0, 0, CZ), (TILT, 0, 8.0 * side))]


def far_ball(m, arts, side):
    """Clear ball and funnel of the far version."""
    ball = [(BALL * math.sin(math.radians(t)), BALL * math.cos(math.radians(t))) for t in (126, 92, 55, 18)]
    shell = geo.loft("f", _rings(ball, 14), m["sclear"], False, True)
    if sum(p.normal.dot(p.center) * p.area for p in shell.data.polygons) < 0:
        shell.data.flip_normals()
    geo.shade(shell, math.radians(80))
    lip = [ball[0], (32.0, -21.0)]
    cup = geo.loft("f", _rings(lip, 14), m["sclear"], False, False)
    if sum(p.normal.y * p.area for p in cup.data.polygons) > 0:
        cup.data.flip_normals()
    uv = arts["glass"]
    out = [_field(cup, uv["cup"], lip), _field(shell, uv["ball"], ball)]
    for o in out:
        geo.move(o, (0, 0, CZ), (TILT, 0, 8.0 * side))
    return out


def amplifier(m, arts):
    """Black module in a clear case: apple on top, headphone socket in front, three leads at the rear."""
    w, d, h = AMP
    core = geo.prism("amp_core", geo.rrect(w - 5, h - 5, 5.4, 5, 0, h / 2), "y", -d / 2 + 5.0, d / 2 - 5.5, m["amp"], 0.4, 1)
    s, y = geo.rrect(w - 9, 6.0, 2.99, 5, 0, h / 2), d / 2 - 5.5
    inlay = geo.prism("amp_inlay", s, "y", y, y + 0.7, m["ring"])  # white plate the three leads stand in
    jack = geo.decal("d_ampface", 12.0, 4.0 * 2.0, (0, -d / 2 + 4.95, h / 2), (1, 0, 0), (0, 0, 1), m["sheet"], _mid(arts["ampface"][0], 0.4, 0.8))
    q = [(1.6, -d / 2 - 0.8), (0.2, -d / 2 + 0.2), (0.0, -d / 2 + 1.6), (0.0, d / 2 - 2), (1.6, d / 2)]
    skin = geo.loft("amp_case", [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, 7.6 - i, 5, 0, h / 2), y) for i, y in q], m["sclear"], False, True)
    gl.toned(skin, arts["glass"], 160)
    d_ = m["decal"]
    top = [geo.decal("d_ampapple", 7.6, 7.6, (0, 0, h - 2.42), (1, 0, 0), (0, 1, 0), d_, arts["apple_line"][0])]
    boots = [geo.cylinder("amp_boot", 2.0 if x else 2.6, y, d / 2 + 5, "y", m["cord"], (x, h / 2), 8, 0.3) for x in (-9, 0, 9)]
    return [core, inlay, jack, *boots, *top, skin]


def _mid(r, fu, fv):
    u, v, a, b = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, (r[2] - r[0]) * fu / 2, (r[3] - r[1]) * fv / 2
    return (u - a, v - b, u + a, v + b)


def brick(m, arts):
    """Power adapter: a flat tube with round flanks; its two ends are set back. Mains inlet at +Y, low voltage lead at -Y."""
    w, d, h = BRICK

    def sec(i, r=None):
        return geo.rrect(w - 2 * i, h - 2 * i, h / 2 - i - 0.01, 8, 0, h / 2 + 0.5)

    q = [(9.5, -d / 2 + 15), (8.6, -d / 2 + 2), (7.6, -d / 2 + 0.4), (1.2, -d / 2), (0.0, -d / 2 + 1.2), (0.0, d / 2 - 1.2), (1.2, d / 2), (7.6, d / 2 - 0.4), (8.6, d / 2 - 2), (9.5, d / 2 - 15)]
    body = geo.loft("brick_case", [geo.xz(sec(i), y) for i, y in q], m["brick"])
    out = [body]
    flat = [p.index for p in body.data.polygons if abs(p.normal.z) > 0.6 and abs(p.normal.y) < 0.1 and abs(p.center.z - h / 2) > 13]  # the holes run on over the start of the curve
    body.data.materials.append(m["sheet"])
    lay = pl.layer(body.data, "art").data
    for i in flat:
        p = body.data.polygons[i]
        p.material_index = 1
        for li in p.loop_indices:
            v = body.data.vertices[body.data.loops[li].vertex_index].co
            up = p.normal.z > 0
            lay[li].uv = gl.put(arts["brick" if up else "bricklow"][0], 0.5 + v.y / d, 0.5 - v.x / BRICK_PRINT * (1 if up else -1))
    out.append(geo.decal("d_brick", 7.5, 7.5, (0, 0, h + 0.62), (1, 0, 0), (0, 1, 0), m["decal"], arts["apple_brick"][0]))
    for s in (-1, 1):  # comb of air slits round the set-back ends
        y = s * (d / 2 - 8.0)
        for i in range(27):
            run, half, r = (i - 13) * 3.3, (w - h) / 2, h / 2 - 9.2
            a = max(0.0, abs(run) - half) / r  # the outermost ones lie in the round
            x = math.copysign(min(abs(run), half) + r * math.sin(a), run)
            for up in (-1, 1):
                at = [(x + 0.8 * p * math.cos(a), y + q, h / 2 + 0.5 + up * r * math.cos(a) - 0.8 * p * math.copysign(math.sin(a), run) * up) for p, q in ((-1, -3.2), (1, -3.2), (1, 3.2), (-1, 3.2))]
                out.append(geo.face("brick_slit", at, (-math.copysign(math.sin(a), run), 0, -up), m["dark"]))
    c = ports.circle
    out.append(geo.loft("brick_boot", [geo.xz(ports.at(c(r, 16), 0, h / 2 + 0.5), y) for r, y in ((6.0, -d / 2 + 15), (6.0, -d / 2 + 9), (5.2, -d / 2 + 8), (3.6, -d / 2 + 8), (3.4, -d / 2 - 3))], m["cord"], False, True))
    o, i = ports.iec_outline(27.5, 19.6, 5.4, 2.0), ports.iec_outline(24.6, 16.8, 5.0, 1.4)
    y = d / 2 - 15
    out.append(ports.turned("brick_iec", [(o, y - 0.2), (o, y + 4.0), (i, y + 4.0), (i, y - 9)], m["dark"], 0, h / 2 + 0.5))
    out.append(ports.plate("brick_iecin", i, 0, h / 2 + 0.5, y - 8.8, m["black"]))
    for x, z in ((-7, 2), (7, 2), (0, -2)):
        out.append(geo.box("brick_pin", (2.0, 10, 4.0), (x, y - 3, h / 2 + 0.5 + z - 2), m["steel"], 0.3, 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(geo.box("brick_foot", (14, 6, 0.8), (sx * 29, sy * 69, 0.0), m["brickd"], 0.2, 1))
    return out


BRICK_PRINT = 104.0
BRICK_DC = (0.0, -BRICK[1] / 2 - 3.0, BRICK[2] / 2 + 0.5)
BRICK_AC = (0.0, BRICK[1] / 2 - 11.0, BRICK[2] / 2 + 0.5)
