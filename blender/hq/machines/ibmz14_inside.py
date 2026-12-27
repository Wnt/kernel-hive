"""Bodies of the drawers of the IBM z14 whose insides no picture shows: plain steel boxes behind their fronts. Their depth is an
ESTIMATE, half of the frame less the space behind the doors. The processor drawer is ibmz14_incpc.py, the I/O cards ibmz14_incard.py,
the cooling ibmz14_incool.py."""

from machines.ibmz14_inkit import D, Inner

BODY = 520.0


def body(s, x0, x1, z0, z1, top="lid", d0=D + 60.5, deep=BODY):
    """Closed sheet-metal box behind a front."""
    s.lie(top, x0, x1, d0, d0 + deep, z1)
    s.lie("lid", x0, x1, d0, d0 + deep, z0, -1)
    s.flanks("flank", x0, x1, d0, d0 + deep, z0, z1)
    s.quad([(x1, d0 + deep, z0), (x0, d0 + deep, z0), (x0, d0 + deep, z1), (x1, d0 + deep, z1)], s.rects["flank"][0])


__all__ = ["BODY", "Inner", "body"]
