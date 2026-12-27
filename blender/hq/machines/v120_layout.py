"""Where things stand on the desk of the Sun Fire V120, and the measurements that its files share. Millimetres.

Desk frame: origin at the desk-top centre, front -Y. Frame of the server: x 0 in its middle, y 0 at the face of the bezel, z 0 on
the desk. Sizes from Sun's site guide (43.6 x 436.7 x 478 mm); places from the straight front, rear and top drawings of the service
manual, 3.12, 2.155 and 1.761 pixels a millimetre, checked on the photos listed in v120.sources.md.
"""

AT = (-312.0, -262.0, 0.0)  # the server
MON = (216.0, 90.0, 0.0)  # middle of the monitor's footprint
KEYS = (204.0, -292.0, 0.0)
MOUSE = (508.0, -282.0, 0.0)

W, H = 209.5, 43.6  # half width of the sheet metal, height of the top
RUN = 218.35  # half width over the plastic runners and the bezel
EAR = 236.35  # half width over the rack brackets
F, R = 20.5, 476.4  # front and rear edge of the sheet metal
DEEP = 14.4  # how far the right part of the rear stands back
RI = R - DEEP


def rx(px):
    """x of a column of the rear drawing (kasikirja-zoom-rear.jpg); its left is +x."""
    return (526.5 - px) / 2.155


def rz(py):
    return (123.0 - py) / 2.155


def tx(px):
    """x of a column of the top drawing (kasikirja-zoom-top.jpg)."""
    return (px - 421.5) / 1.761


def ty(py):
    return (865.0 - py) / 1.761


VGA = (rx(753), 30.6)  # HD15 of the PGX64
USB = ((rx(719.5), 11.6), (rx(758), 11.6))
STEP = rx(700)  # x where the rear steps back
