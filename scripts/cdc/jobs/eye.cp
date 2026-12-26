#$ 20000
#$ EYE,7,7777,20000.
#$ INPUT.
"""EYE: the two round tubes as a pair of eyes. They look about, they blink, a key closes them."""

KEND = TEXT((152, 40, "PRESS ANY KEY TO END"))
MTAB = ARRAY(8)
MDOT = ARRAY(1600)
UX = ARRAY(64)
UY = ARRAY(64)


def RANDOM():
    IRAN = IRAN * 44485709377909
    R = FLOAT(IRAN) * 3.552713678800501e-15


def POINT():
    """A dot at PX, PY from the middle of the tube, in the picture that is not on show."""
    IX = INT(PX + 256.0) | 0o6000
    IY = INT(PY + 256.0) | 0o7000
    MWORD = ((IX << 24) | (IY << 12)) | IX
    MDOT[IBASE + NDOT] = ((IX << 48) | (IY << 36)) | MWORD
    NDOT = NDOT + 1


def LID():
    """The edges of the two lids at PX."""
    Q = 1.0 - PX * PX * 0.0000227
    TOP = OPEN * Q * 112.0 - (1.0 - OPEN) * Q * 40.0
    BOT = 0.0 - Q * 78.0


def INSIDE():
    """A dot of the eyeball, unless a lid covers it."""
    LID()
    if PY < TOP and PY > BOT:
        POINT()


def EYEBALL():
    for I in range(64):
        PX = EX + UX[I] * 74.0
        PY = EY + UY[I] * 74.0
        INSIDE()
        PX = EX + (UX[I] * 0.98 - UY[I] * 0.049) * 77.0
        PY = EY + (UY[I] * 0.98 + UX[I] * 0.049) * 77.0
        INSIDE()
        PX = EX + UX[I] * 30.0
        PY = EY + UY[I] * 30.0
        INSIDE()
        if (I & 1) == 1:
            PX = EX + UX[I] * 24.0
            PY = EY + UY[I] * 24.0
            INSIDE()
            PX = EX + UX[I] * 38.0
            PY = EY + UY[I] * 38.0
            INSIDE()
            PX = EX + UX[I] * 47.0
            PY = EY + UY[I] * 47.0
            INSIDE()
            PX = EX + UX[I] * 65.0
            PY = EY + UY[I] * 65.0
            INSIDE()
        if (I & 3) == 0:
            PX = EX + UX[I] * 16.0
            PY = EY + UY[I] * 16.0
            INSIDE()
            PX = EX + UX[I] * 56.0
            PY = EY + UY[I] * 56.0
            INSIDE()
        if (I & 7) == 0:
            PX = EX + UX[I] * 8.0
            PY = EY + UY[I] * 8.0
            INSIDE()


def LIDS():
    for I in range(85):
        PX = FLOAT(I * 5 - 210)
        LID()
        PY = TOP
        POINT()
        PY = BOT
        POINT()
        PY = TOP + 34.0 * Q + 4.0
        POINT()
        if (I & 7) == 2:
            QX = PX * 0.028
            QY = OPEN * 5.0 - 1.5
            for J in range(1, 6):
                PX = PX + QX
                PY = TOP + FLOAT(J) * QY
                POINT()


def SHOW():
    """This picture on both tubes from the next drawing on, then the other half to draw in."""
    MTAB[2] = ((0o7010 << 48) | (NDOT << 36)) | (ADDR(MDOT) + IBASE)
    MTAB[3] = ((0o7110 << 48) | (NDOT << 36)) | (ADDR(MDOT) + IBASE)
    for I in range(8):
        IDRAWN = (MTAB[1] >> 48) & 0o7777
        INOW = IDRAWN
        while INOW == IDRAWN:
            INOW = (MTAB[1] >> 48) & 0o7777
    KEY = MTAB[1] & 0o7777
    IBASE = 800 - IBASE
    NDOT = 0


UX[0] = 1.0
UY[0] = 0.0
for I in range(1, 64):
    UX[I] = UX[I - 1] * 0.9951847266721969 - UY[I - 1] * 0.0980171403295606
    UY[I] = UY[I - 1] * 0.9951847266721969 + UX[I - 1] * 0.0980171403295606
IRAN = 7654321
IBASE = 0
NDOT = 0
OPEN = 0.0
MOVE = 0
EX = 0.0
EY = 0.0
TX = 0.0
TY = 0.0
WIDE = 1.0
MTAB[0] = 0
MTAB[1] = 0
MTAB[4] = ((0o7100 << 48) | (LEN(KEND) << 36)) | ADDR(KEND)
MTAB[5] = 0
EYEBALL()
LIDS()
MTAB[2] = 0o7010 << 48
MTAB[3] = 0o7110 << 48
REQUEST("TUB", MTAB)
KEY = 0
IFRAME = 0
IBLINK = 30
ILOOK = 20
while KEY == 0 and IFRAME < 1800:
    IFRAME = IFRAME + 1
    ILOOK = ILOOK - 1
    if ILOOK < 0:
        RANDOM()
        TX = R * 200.0 - 100.0
        RANDOM()
        TY = R * 70.0 - 32.0
        RANDOM()
        if R < 0.3:
            TX = 0.0
            TY = 0.0
        RANDOM()
        ILOOK = 5 + INT(R * 26.0)
    EX = EX + (TX - EX) * 0.35
    EY = EY + (TY - EY) * 0.35
    IBLINK = IBLINK - 1
    WIDE = 1.0
    if IBLINK < 2:
        WIDE = 0.0
    if IBLINK < 0:
        RANDOM()
        IBLINK = 14 + INT(R * 50.0)
    OPEN = OPEN + (WIDE - OPEN) * 0.6
    EYEBALL()
    LIDS()
    SHOW()
MTAB[0] = 1 << 48
