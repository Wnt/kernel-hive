"""Places on the outside of the Silicon Graphics Indigo2, in the machine's own frame: x 0 in the middle and to the right seen from
the front, y to the rear, z 0 the desk. Millimetres.

Front: a straight long-lens photo at 0.3655 mm to the pixel. Rear, bay behind the door and inside: photos of one teal machine,
each camera solved from the corners of the case. Sources: indigo2.sources.md.
"""

L, R = -235.0, 231.0  # planes of the ribs; the smooth part of the right side stands up to JUT further out
F, B = -232.0, 234.0
TOP = 127.0
JUT = 4.0
DEEP = 6.3  # depth of the slots
CORNER = 5.0

# --- ribs: number 0 on top, 15 above the foot rail -----------------------------------------------------------------
PITCH, RIB = 7.36, 4.4


def rib(i):
    z = TOP - PITCH * i
    return z - RIB, z


RAIL = (4.2, 8.4)  # foot rail, part of the base tray
LOW = 12.2  # lower edge of everything that lifts off the tray

SEAM = -104.0  # joint between the fixed left part and the door
DOOR_Z = 60.9  # lower edge of the door
HINGE = (F, 61.4)
DOOR_BACK, STRIP_BACK = -226.3, -206.0  # joints on the top and the right side behind the door and behind the bezel
TILT_X = 5.0  # the short joint on the top runs a little to the right


def line_front(x):
    """Height at which the smooth part meets the plane of the ribs, on the front."""
    return 121.1 - 0.123 * (x + 169.0)


def line_right(y):
    y0 = -128.0
    return 72.0 - (y - F) * 0.023 if y < y0 else 69.6 - 0.155 * (y - y0)


def swell(d):
    """How far the smooth part stands out, `d` mm above its line; below it falls back to the floor of the slots."""
    if d >= 0:
        t = min(1.0, d / 36.0)
        return JUT * (1 - (1 - t) ** 2)
    return max(-DEEP, 0.22 * d - 0.096 * d * d)


CUBE = (-207.6, 106.9, 8.9)
WORD = (-195.3, -146.0, 107.0)
INDIGO = (130.8, 226.6, 101.6, 113.4)
XZ = (212.0, 24.0, 10.4)
POWER = (-120.6, 62.2)  # end of the light pipe in the slot
PADS = ((SEAM + 0.4, -78.6), (194.0, 219.0))

# --- behind the door -------------------------------------------------------------------------------------------------
BAY = -219.0  # front face of the bezel
FRAME = (SEAM + 0.6, 226.8, 61.5, 124.6)
CD_HOLE = (-66.1, 82.4, 78.0, 119.6)
LATCHES = ((-93.1, -79.3, 106.2, 119.5), (207.5, 221.5, 109.4, 122.4))
BUTTON = (-96.0, -77.2, 79.1, 99.0)
RESET = (-87.6, -79.3, 68.5, 76.6)
LOCK = (84.6, 97.6, 90.2, 114.5)
BLANK = (99.4, 182.6, 73.3, 121.2)
NARROW = (185.0, 206.4, 73.6, 121.4)
SQUARES = [(119.2 + 12.6 * i, 80.7) for i in range(5)]

CD_Y = -209.0  # plane of the drive's front
CD = (-65.0, 81.0, 80.0, 121.0)
CD_DOOR = (-57.0, 74.1, 98.8, 117.5)
JACK, PIN = (-47.8, 87.8), (-26.2, 94.7)
WHEEL, LAMP, EJECT = (-32.0, -19.2, 84.8, 87.9), (40.7, 45.0, 85.8, 89.4), (55.7, 69.0, 83.8, 91.3)

# --- rear -----------------------------------------------------------------------------------------------------------
REAR = 221.0  # sheet metal, drawn in from the edge of the case
PANEL = (-217.4, 229.4, 8.0, 111.4)
FAN = (172.6, 61.6, 44.6)  # middle and largest ring of the guard
FAN_HOLE = (128.0, 218.0, 12.0, 107.5)
FAN_SCREWS = ((217.3, 101.1), (131.0, 101.1), (217.3, 16.0), (131.0, 16.0))
SUPPLY = (95.9, 229.0, 9.0, 110.6)
INLET = (110.3, 53.3)
SERIAL = ((72.4, 88.8), (51.7, 88.7))  # 2, 1
PS2 = ((72.5, 63.5), (51.7, 63.4))  # keyboard, mouse
AUI, PAR = (31.3, 78.0), (5.5, 71.2)
RJ, ISDN = (-0.6, 21.2), (-25.8, 21.3)
SCSI = (-81.7, 17.4)
AUDIO = [-143.5 - 12.85 * i for i in range(5)]
AUDIO_Z = 20.5
SLIT = (92.4, 96.2, 86.3, 110.0)
MODEL = (-44.8, -9.7, 42.7, 99.8)
MAKER = (23.0, 79.4, 14.6, 48.7)
CAGE = (-186.6, -73.4, 33.6, 111.0)
CAGE_Y = 195.0
CARDS = [(80.4 + 20.3 * k - 6.7, 80.4 + 20.3 * k + 6.7) for k in (1, 0, -1, -2)]
CARD_X = (-186.0, -84.8)
VIDEO26, VIDEO60 = -119.3, -161.8
V13W3, STEREO, SYNC = -121.9, -159.4, -175.1
SCREWS = [(116.0, 97.0), (91.5, 20.0), (17.0, 18.6), (-47.6, 71.0), (-42.4, 17.4), (-120.4, 17.6), (-133.0, 22.8), (-207.6, 20.6), (72.4, 99.3), (51.7, 99.3), (72.5, 74.0), (51.7, 74.0)]  # fmt: skip


def vents():
    """Punched fields on both sides of the card cage: (x, z) of every hole."""
    out = []
    for i in range(3):
        out += [(-56.6 - 4.85 * i, 107.1 - 2.85 * (i % 2 == 0) - 5.7 * k) for k in range(14)]
    for i in range(6):
        out += [(-192.6 - 4.85 * i, 104.3 - 2.85 * (i % 2) - 5.7 * k) for k in range(14)]
    return [q for q in out if q[1] > 27.5]
