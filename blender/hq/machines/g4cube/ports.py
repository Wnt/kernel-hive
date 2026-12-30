"""Sockets on the underside of the Cube, and the two plugs that sit there. Positions in the Cube's own frame, x to the right
as seen from below with the rear at the bottom, y towards the rear; P is the height of the bottom plate.

Everything is first built looking to +Y with its plan in x and z, as in ports.py, then turned to look down (`down`).
SCALED from the underside photos by the pitch of the holes; the depth of the sockets is an ESTIMATE."""

import math

import geo
import pipeline as pl
import ports

P = 57.6
ADC, VGA, DC = (-3.0, 77.6), (38.2, 77.6), (57.5, 54.8)


def down(parts, at=(0, 0, 0)):
    """Local (x, depth, z) becomes x, rear and down."""
    for o in parts:
        geo.move(o, (at[0], at[1], at[2] + P), (-90, 0, 0))
    return parts


def shaped(name, pts, x, z, y, mat, rect=None, size=None, flip=1):
    """Flat face looking to local +Y; its print stands as seen from below, rear at the bottom."""
    ob = geo.face(name, [(x + a, y, z + b) for a, b in pts], (0, 1, 0), mat)
    if rect:
        lay = pl.layer(ob.data, "art").data
        u0, v0, u1, v1 = rect
        for lp in ob.data.loops:
            c = ob.data.vertices[lp.vertex_index].co
            u, v = 0.5 + (c.x - x) / size[0], 0.5 - (c.z - z) / size[1]
            lay[lp.index].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)
    return ob


def frame(m, w, h, r, x, z, wall=1.7, deep=5.0, mat="navy"):
    """Glossy dark translucent frame round a socket: a rounded bead that dips inwards."""
    q = [(0.0, 0.0), (0.05, 0.6), (0.45, 1.05), (wall - 0.5, 1.05), (wall, 0.5), (wall + 0.2, -deep)]
    return ports.turned("io_frame", [(geo.rrect(w - 2 * i, h - 2 * i, max(r - i, 0.3), 3), y) for i, y in q], m[mat], x, z)


def ethernet(m):
    x, z = -56.7, 49.3
    return [frame(m, 21.5, 17.7, 2.2, x, z), *ports.rj45(m, x, z, -0.7, 16.8, 13.4, up=True),
            shaped("io_back", geo.rrect(20, 16, 1), x, z, -3.0, m["navy2"])]  # fmt: skip


FW = [(0, -6.7), (4.1, -4.0), (4.1, 6.7), (-4.1, 6.7), (-4.1, -4.0)]


def firewire(m):
    x0, z0 = -32.5, 54.0
    out = [frame(m, 24.0, 24.4, 5.2, x0, z0), shaped("io_back", geo.rrect(22, 22, 4), x0, z0, -2.4, m["navy"])]
    out.append(geo.box("io_rib", (1.0, 2.4, 21.6), (x0, -1.2, z0 - 10.8), m["navy2"], 0.2, 1))
    for x in (-38.1, -27.0):
        a = ports.rounded(FW, 0.9, 2)
        b = ports.rounded([(p * 0.83, q * 0.87) for p, q in FW], 0.7, 2)
        out.append(ports.turned("io_fw", [(a, -3.0), (a, 0.5), (b, 0.5), (b, -6.0)], m["steel"], x, 53.6))
        out.append(ports.plate("io_fwin", b, x, 53.6, -5.8, m["black"]))
        out.append(geo.box("io_fwt", (2.0, 5.0, 7.0), (x, -3.2, 53.6 - 2.6), m["dark"], 0.3, 1))
        for s in (-1, 1):
            for k in range(3):
                out.append(geo.box("io_fwp", (0.2, 4.4, 1.0), (x + s * 1.05, -3.2, 53.6 - 1.6 + 2.1 * k), m["gold"], 0))
    return out


def usb(m):
    x0, z0 = 0.9, 51.9
    out = [frame(m, 38.3, 11.0, 1.8, x0, z0), shaped("io_back", geo.rrect(36, 9, 1), x0, z0, -1.6, m["navy"])]
    for x in (-9.2, 10.3):
        a, b = geo.rrect(14.0, 6.6, 0.6, 2), geo.rrect(12.6, 5.3, 0.3, 2)
        out.append(ports.turned("io_usb", [(a, -2.0), (a, 0.2), (b, 0.2), (b, -7.0)], m["steel"], x, z0 - 0.1))
        out.append(ports.plate("io_usbin", b, x, z0 - 0.1, -6.8, m["black"]))
        out.append(geo.box("io_usbt", (11.2, 6.0, 1.9), (x, -3.8, z0 + 0.1), m["dark"], 0.2, 1))
        for k in range(4):
            out.append(geo.box("io_usbp", (1.0, 5.4, 0.15), (x + (k - 1.5) * 2.3, -3.8, z0 - 0.05), m["gold"], 0))
        for s in (-1, 1):  # spring fingers of the shell
            out.append(geo.box("io_usbf", (2.0, 1.2, 0.5), (x + s * 2.9, -0.5, z0 - 2.9), m["steel"], 0.1, 1))
    return out


def modem(m):
    x, z = 30.3, 53.9
    body = geo.box("io_rj11", (13.4, 10, 15.4), (x, -5.6, z - 7.7), m["black"], 0.3, 1)
    o = [(-5.0, 5.2), (5.0, 5.2), (5.0, -2.0), (3.2, -2.0), (3.2, -4.0), (1.7, -4.0), (1.7, -5.4), (-1.7, -5.4), (-1.7, -4.0), (-3.2, -4.0), (-3.2, -2.0), (-5.0, -2.0)]
    geo.cut(body, [geo.prism("s", [(x + a, z + b) for a, b in o], "y", -9, 3, None)], m["black"], m["black"])
    out = [frame(m, 16.0, 18.0, 1.8, x, z), body]
    for k in range(4):
        out.append(geo.box("io_rj11c", (0.45, 5.5, 0.4), (x + (k - 1.5) * 1.05, -5.6, z + 4.0), m["gold"], 0))
    return out


def power(m, arts):
    x, z = DC
    c = ports.circle
    q = [(8.65, 0.0), (8.6, 0.7), (8.1, 1.2), (6.7, 1.2), (6.1, 0.6), (6.0, -4.0)]
    out = [ports.turned("io_dc", [(c(r, 28), y) for r, y in q], m["navy"], x, z)]
    out.append(ports.turned("io_dcs", [(c(6.0, 24), -4.0), (c(6.0, 24), 0.5), (c(5.4, 24), 0.5), (c(5.4, 24), -3.0)], m["liner"], x, z))
    out.append(shaped("io_dcf", c(5.45, 24), x, z, -1.6, m["sheet"], arts["dcface"][0], (11.2, 11.2)))
    return out


def buttons(m):
    out = []
    c = ports.circle
    for x in (-67.8, -57.1):
        q = [(4.8, 0.0), (4.75, 0.7), (4.2, 1.35), (3.4, 1.35), (2.8, 0.9)]
        out.append(ports.turned("io_button", [(c(r, 22), y) for r, y in q], m["navy2"], x, 77.9))
        out.append(ports.turned("io_lens", [(c(2.8, 22), 0.85), (c(2.1, 22), 1.05)], m["lens"], x, 77.9, False, True))
    out.append(shaped("io_reset", [(-0.95, -1.15), (1.15, 0.0), (-0.95, 1.15)], -67.8, 77.9, 1.12, m["white"]))
    ring = [(c(1.9, 18), 1.0), (c(1.85, 18), 1.12), (c(1.5, 18), 1.12)]
    v = [(-1.6, -0.3), (-1.0, -0.3), (0.0, 0.75), (1.0, -0.3), (1.6, -0.3), (1.6, 0.05), (1.1, 0.05), (0.0, 1.25), (-1.1, 0.05), (-1.6, 0.05)]
    out.append(shaped("io_nmiv", v, -57.1, 77.9, 1.14, m["white"]))
    out.append(ports.turned("io_nmi", ring, m["white"], -57.1, 77.9))
    return out


def torx(m, arts, x, z, r=3.2, y=0.0):
    c = ports.circle
    out = [ports.turned("io_screw", [(c(r, 18), y - 0.2), (c(r, 18), y + 0.7), (c(r - 0.5, 18), y + 1.1)], m["steel"], x, z, False, True)]
    out.append(_print(m, arts, "torx", x, z, y + 1.15, r * 1.45))
    return out


def _print(m, arts, name, x, z, y, h):
    rect, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, (x, y, z), (1, 0, 0), (0, 0, -1), m["decal"], rect)


def card(m, arts):
    """Bracket of the graphics card behind its long opening: ADC with two spring clips, then VGA with its posts."""
    x0, z0, y = 14.6, 77.4, -1.4
    o = geo.rrect(81.2, 11.4, 5.68, 6)
    out = [ports.turned("io_cardrim", [(o, 0.0), (o, y - 0.3)], m["silver"], x0, z0), ports.plate("io_bracket", geo.rrect(81.4, 11.6, 5.7, 6), x0, z0, y, m["bronze"])]
    x, z = ADC
    a, b = geo.rrect(33.0, 9.8, 4.2, 4), geo.rrect(31.2, 8.0, 3.4, 4)
    f = geo.rrect(35.0, 11.0, 5.0, 4)
    out.append(ports.turned("io_adc", [(f, y), (a, y + 1.0), (a, y + 5.0), (b, y + 5.0), (b, y + 2.0)], m["steel"], x, z))
    out.append(shaped("io_adcf", b, x, z, y + 4.2, m["sheet"], arts["adc"][0], (31.4, 8.2)))
    for s in (-1, 1):
        out.append(geo.box("io_clip", (0.7, 4.6, 5.4), (x + s * 17.6, y + 2.2, z - 2.7), m["steel"], 0.2, 1))
        out.append(geo.box("io_clip", (2.0, 0.7, 2.4), (x + s * 18.4, y + 4.3, z - 1.2), m["steel"], 0.2, 1))
        c = ports.circle
        out.append(ports.turned("io_clips", [(c(1.6, 12), y), (c(1.6, 12), y + 1.2), (c(1.0, 12), y + 1.7)], m["steel"], x + s * 19.5, z, False, True))
    x, z = VGA
    w, h = 16.9, 8.3

    def d(p, q, r=1.8):  # the wide side of the shell looks to the front of the machine
        return [(-u, -v) for u, v in ports.dshape(w + p, h + q, r)]

    out.append(ports.turned("io_vga", [(d(4, 3.4, 2.6), y), (d(1.2, 1.2, 2), y + 1.4), (d(1.2, 1.2, 2), y + 5.8), (d(0, 0), y + 5.8), (d(0, 0), y + 1.0)], m["steel"], x, z))
    out.append(shaped("io_vgaf", d(0.1, 0.1), x, z, y + 5.0, m["sheet"], arts["de15"][0], (17.3, 8.7)))
    out += [ports.standoff(m, x + s * 12.3, z, y, 5.0, 2.7) for s in (-1, 1)]
    out.append(_print(m, arts, "cardprint", 20.6, 77.6, y + 0.06, 7.9))
    return out


def sockets(m, arts):
    out = ethernet(m) + firewire(m) + usb(m) + modem(m) + power(m, arts) + buttons(m)
    out += torx(m, arts, -30.9, 77.8) + torx(m, arts, 60.3, 77.8)
    return out + card(m, arts)


def ports_all(m, arts):
    return down(sockets(m, arts))


def adc_plug(m):
    """Plug of the display lead: moulded hood, oval steel nose, short relief. Leaves at local y = 40. ESTIMATE."""
    x, z = ADC
    s = [(36, 14.5, 5.5, 3.8), (38, 16.0, 6.5, 4.6), (38, 16.0, 6.5, 19), (32, 15, 6.5, 24), (15, 12.5, 5.8, 28), (11.5, 11.5, 5.6, 29)]
    s += ports.relief(10.6, 29.2, 38, 3, 8.6)
    return down([ports.grip("p_adc", s, m["cord"], x, z), geo.prism("p_adcn", geo.rrect(30.6, 7.4, 3.0, 3, x, z), "y", 1.5, 4.2, m["steel"])])


def dc_plug(m):
    x, z = DC
    c = ports.circle
    q = [(8.7, 5.4), (8.7, 18.0), (8.4, 20.6), (7.4, 23.2), (5.8, 25.0), (4.2, 25.8), (3.2, 26.0)]
    white = ports.turned("p_dc", [(c(r, 20), y) for r, y in q], m["white"], x, z, False, True)
    geo.shade(white, math.radians(50))
    ring = ports.turned("p_dcring", [(c(r, 20), y) for r, y in ((6.4, 1.9), (8.6, 1.9), (9.0, 2.3), (9.0, 5.0), (8.7, 5.4))], m["liner"], x, z)
    steel = ports.turned("p_dcn", [(c(6.4, 20), 0.9), (c(6.4, 20), 2.0)], m["steel"], x, z, True)
    return down([white, ring, steel])
