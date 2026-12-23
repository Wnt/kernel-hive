"""Tracks of the Apple IIGS main board: bundles that follow the photo, none of them across another."""

import math

from machines import iigs_layout as lay

try:
    from PIL import Image, ImageChops, ImageDraw
except ImportError:
    Image = ImageChops = ImageDraw = None


class Taken:
    """Coarse map of the copper that is already there: tracks on one side of a board never cross."""

    def __init__(self, sh, step=2):
        self.sh, self.q = sh, 1 / step
        self.im = Image.new("L", (sh.im.width // step + 1, sh.im.height // step + 1), 0)

    def free(self, pts):
        """Mark the line, unless it would run over an older one."""
        p = [tuple(v * self.q for v in self.sh.px(*c)) for c in pts]
        new = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(new).line(p, fill=255, width=2)
        if ImageChops.multiply(new, self.im).getbbox():
            return False
        self.im = ImageChops.lighter(self.im, new)
        return True


def bundle(sh, taken, n, pitch, path, col, w=0.3):
    """Parallel tracks along a path given in photo pixels; corners are cut by the mitre of the offset."""
    q = [lay.mm(*p) for p in path]
    p = pitch * 0.192
    for i in range(n):
        o = (i - (n - 1) / 2) * p
        out = []
        for j, (x, y) in enumerate(q):
            nrm = []
            for a, b in ((j - 1, j), (j, j + 1)):
                if 0 <= a and b < len(q):
                    dx, dy = q[b][0] - q[a][0], q[b][1] - q[a][1]
                    ln = math.hypot(dx, dy) or 1
                    nrm.append((-dy / ln, dx / ln))
            mx, my = sum(v[0] for v in nrm), sum(v[1] for v in nrm)
            s = 2 / max(mx * mx + my * my, 0.6) if len(nrm) > 1 else 1
            out.append((x + mx * o * s, y + my * o * s))
        if taken.free(out):
            sh.line(out, col, w)
