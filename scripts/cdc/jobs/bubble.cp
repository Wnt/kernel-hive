#$ 40000
#$ BUBBLE,7,7777,40000.
#$ INPUT.
"""BUBBLE: photographs of a bubble chamber, made up and measured.

A beam particle comes in from the left and strikes a proton. What flies out bends in the
magnetic field, one charge one way and one the other, and bends more as it slows down.
The left tube shows the bubbles, the right one the measurements. A key ends it; the last
photograph is printed.
"""

NAMES = WORDS("BEAM", "1", "2", "3", "4", "5", "6", "7")
KTITLE = TEXT((64, 408, "BUBBLE CHAMBER"), (80, 368, "EVENT"))
KHEAD = TEXT(
    (56, 320, "TRACK CHARGE RADIUS MOMENTUM BUBBLES"),
    (56, 308, "               MM    MEV/C"),
    (72, 120, "FIELD 20 KILOGAUSS   1 MM A POINT"),
    (104, 88, "PRESS ANY KEY TO PRINT THIS"),
    (104, 76, "PHOTOGRAPH AND END THE JOB"),
)
KPAGE = CARDS("1", " CONTROL DATA 6600   BUBBLE CHAMBER, COMPUTED PHOTOGRAPH AND MEASUREMENTS", " ")
KCOLS = CARDS("0         TRACK    CHARGE    RADIUS MM   MEV/C     BUBBLES")
KFET = WORDS("OUTPUT", 0, 0, 0, 0)

MTAB = ARRAY(16)
MDOT = ARRAY(3200)
MNUM = ARRAY(48)
MCELL = ARRAY(5700)
MBUF = ARRAY(1500)
X = ARRAY(8)
Y = ARRAY(8)
C = ARRAY(8)
S = ARRAY(8)
BEND = ARRAY(8)
GROW = ARRAY(8)
RAD = ARRAY(8)
LIVE = ARRAY(8)
KHITS = ARRAY(8)
KPHASE = ARRAY(8)


def RANDOM():
    IRAN = IRAN * 44485709377909
    R = FLOAT(IRAN) * 3.552713678800501e-15


def DIGITS():
    """The number N as six characters in the low 36 bits of NWORD, blanks before it."""
    NWORD = 0
    IPLACE = 0
    M = N
    while IPLACE < 6:
        MTEN = INT(FLOAT(M) / 10.0 + 0.001)
        if M > 0 or IPLACE == 0:
            NCH = 27 + M - MTEN * 10
        else:
            NCH = 45
        NWORD = ((NWORD >> 6) & 0o7777777777) | (NCH << 30)
        M = MTEN
        IPLACE = IPLACE + 1


def POINT():
    """A bubble at PX, PY."""
    if NDOT < 3200:
        IX = INT(PX) | 0o6000
        IY = INT(PY) | 0o7000
        MWORD = ((IX << 24) | (IY << 12)) | IX
        MDOT[NDOT] = ((IX << 48) | (IY << 36)) | MWORD
        NDOT = NDOT + 1


def CROSSES():
    """The four marks that every photograph has, to measure from."""
    NDOT = 0
    for I in range(4):
        PX = 106.0
        if (I & 1) == 1:
            PX = 406.0
        PY = 106.0
        if I > 1:
            PY = 406.0
        CX = PX
        CY = PY
        for J in range(9):
            PX = CX + FLOAT(J * 2 - 8)
            PY = CY
            POINT()
            PX = CX
            PY = CY + FLOAT(J * 2 - 8)
            POINT()


def DIRECT():
    """A direction C1, S1 of length one, forward more often than not."""
    SIZE = 0.0
    while SIZE < 0.1 or SIZE > 1.0:
        RANDOM()
        C1 = R * 1.5 - 0.5
        RANDOM()
        S1 = R * 2.0 - 1.0
        SIZE = C1 * C1 + S1 * S1
    Q = 1.0
    for I in range(9):
        Q = Q * (1.5 - 0.5 * SIZE * (Q * Q))
    C1 = C1 * Q
    S1 = S1 * Q


def EVENT():
    CROSSES()
    IEVENT = IEVENT + 1
    RANDOM()
    X[0] = 14.0
    Y[0] = 226.0 + R * 60.0
    C[0] = 1.0
    S[0] = 0.0
    RAD[0] = 2400.0
    GROW[0] = 1.0
    RANDOM()
    VX = 110.0 + R * 90.0
    RANDOM()
    NTR = 4 + INT(R * 4.0)
    KSIGN = 1
    for K in range(1, 8):
        LIVE[K] = 0
        if K < NTR:
            DIRECT()
            C[K] = C1
            S[K] = S1
            RANDOM()
            RAD[K] = 70.0 + R * R * 900.0
            RANDOM()
            GROW[K] = 1.0008 + R * 0.0025
            RANDOM()
            if K > 2 and R > 0.45:
                RANDOM()
                RAD[K] = 14.0 + R * 40.0
                GROW[K] = 1.0045
            if KSIGN < 0:
                RAD[K] = 0.0 - RAD[K]
            KSIGN = 0 - KSIGN
    for K in range(8):
        KHITS[K] = 0
        if K < NTR:
            BEND[K] = 1.5 / RAD[K]
        for J in range(5):
            MNUM[K * 5 + J] = 0
    LIVE[0] = 1
    N = IEVENT
    DIGITS()
    MNUM[45] = ((0o6260 << 48) | (0o7000 + 368 << 36)) | NWORD
    LTRACK = 0


def NUMBER():
    """N in the right tube's line of track K, at XCOL."""
    DIGITS()
    IY = 0o7000 + 288 - K * 18
    MNUM[K * 5 + J] = (((0o6000 + JCOL) << 48) | (IY << 36)) | NWORD


def MEASURE():
    for K in range(NTR):
        if KHITS[K] > 0:
            J = 0
            JCOL = 40
            N = K
            NUMBER()
            J = 1
            JCOL = 184
            A = RAD[K]
            if A < 0.0:
                A = 0.0 - A
            N = INT(A)
            NUMBER()
            J = 2
            JCOL = 248
            N = INT(A * 0.6)
            NUMBER()
            J = 3
            JCOL = 320
            N = KHITS[K]
            NUMBER()
            NWORD = 0o554555555555
            if RAD[K] < 0.0:
                NWORD = 0o554655555555
            MNUM[K * 5 + 4] = ((0o6000 + 120 << 48) | (0o7000 + 288 - K * 18 << 36)) | NWORD


def STEP():
    """Every track a step of a millimetre and a half further."""
    LTRACK = 0
    for K in range(NTR):
        if LIVE[K] == 1:
            LTRACK = LTRACK + 1
            B = BEND[K]
            C1 = C[K] - S[K] * B
            S1 = S[K] + C[K] * B
            Q = 1.5 - 0.5 * (C1 * C1 + S1 * S1)
            C[K] = C1 * Q
            S[K] = S1 * Q
            BEND[K] = B * GROW[K]
            X[K] = X[K] + C[K] * 1.5
            Y[K] = Y[K] + S[K] * 1.5
            RANDOM()
            PX = X[K] + R * 1.4 - 0.2
            RANDOM()
            PY = Y[K] + R * 1.4 - 0.2
            RANDOM()
            if R < 0.78:
                POINT()
                KHITS[K] = KHITS[K] + 1
            A = X[K] - 256.0
            D = Y[K] - 256.0
            if A * A + D * D > 60000.0 or KHITS[K] > 420:
                LIVE[K] = 0
            if B > 0.24 or B < 0.0 - 0.24:
                LIVE[K] = 0
            if K == 0 and X[0] > VX:
                LIVE[0] = 0
                for J in range(1, NTR):
                    X[J] = X[0]
                    Y[J] = Y[0]
                    LIVE[J] = 1


def SHOW():
    """The table for the program that draws, then wait until it has drawn once more."""
    MTAB[2] = ((0o7010 << 48) | (NDOT << 36)) | ADDR(MDOT)
    IDRAWN = (MTAB[1] >> 48) & 0o7777
    INOW = IDRAWN
    while INOW == IDRAWN:
        INOW = (MTAB[1] >> 48) & 0o7777
    KEY = MTAB[1] & 0o7777


def PUT():
    """A line of NCARD words from KCARD."""
    MBUF[IN] = KWORD
    IN = IN + 1


def PRINT():
    IN = 0
    for I in range(LEN(KPAGE)):
        KWORD = KPAGE[I]
        PUT()
    for I in range(5600):
        MCELL[I] = 0
    for I in range(NDOT):
        IX = (MDOT[I] >> 48) & 0o777
        IY = (MDOT[I] >> 36) & 0o777
        IX = INT(FLOAT(IX) * 0.1745)
        IY = 49 - INT(FLOAT(IY) * 0.0976)
        J = IY * 100 + IX
        MCELL[J] = MCELL[J] + 1
    for IY in range(50):  # with the table under it, one form of 66 lines and the space at its fold
        KWORD = 0o55555555555555555555
        PUT()
        for J in range(10):
            KWORD = 0
            for I in range(10):
                M = MCELL[IY * 100 + J * 10 + I]
                NCH = 0o55
                if M > 0:
                    NCH = 0o57
                if M > 1:
                    NCH = 0o47
                KWORD = (KWORD << 6) | NCH
            PUT()
        KWORD = 0
        PUT()
    for I in range(LEN(KCOLS)):
        KWORD = KCOLS[I]
        PUT()
    for K in range(NTR):
        KWORD = 0o55555555555555555555
        PUT()
        N = K
        for J in range(5):
            if J > 1:
                A = RAD[K]
                if A < 0.0:
                    A = 0.0 - A
                N = INT(A)
            if J == 3:
                N = INT(A * 0.6)
            if J == 4:
                N = KHITS[K]
            DIGITS()
            if J == 1:
                NWORD = 0o555555555545
                if RAD[K] < 0.0:
                    NWORD = 0o555555555546
            KWORD = 0o55555555000000000000 | NWORD
            PUT()
        KWORD = 0
        PUT()
    KFET[0] = KFET[0] | 0o24
    KFET[1] = ADDR(MBUF)
    KFET[2] = ADDR(MBUF) + IN
    KFET[3] = ADDR(MBUF)
    KFET[4] = ADDR(MBUF) + 1500
    REQUEST("CIO", KFET)
    while (KFET[0] & 1) == 0:
        REQUEST("RCL")


IRAN = 1234567
MTAB[0] = 0
MTAB[1] = 0
MTAB[3] = ((0o7101 << 48) | (LEN(KTITLE) << 36)) | ADDR(KTITLE)
MTAB[4] = ((0o7100 << 48) | (LEN(KHEAD) << 36)) | ADDR(KHEAD)
MTAB[5] = ((0o7100 << 48) | (45 << 36)) | ADDR(MNUM)
MTAB[6] = ((0o7101 << 48) | (1 << 36)) | (ADDR(MNUM) + 45)
MTAB[7] = 0
MTAB[2] = 0o7010 << 48
EVENT()
REQUEST("TUB", MTAB)
KEY = 0
while KEY == 0 and IEVENT < 40:
    LTRACK = 1
    while LTRACK > 0 and KEY == 0:
        STEP()
        MEASURE()
        SHOW()
    IWAIT = 0
    while IWAIT < 600 and KEY == 0:
        SHOW()
        IWAIT = IWAIT + 1
    if KEY == 0 and IEVENT < 40:
        IRAN = IRAN + IDRAWN * 2
        EVENT()
MTAB[0] = 1 << 48
PRINT()
