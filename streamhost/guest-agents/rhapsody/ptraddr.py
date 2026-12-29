"""ptraddr.py <station dir>: find the pointer's Point{int16 x,y} in guest RAM.
Moves the PS/2 mouse to a few places, reads the arrow back from the picture, searches all RAM."""

import json, socket, sys, time, os
import numpy as np

T0 = time.time()


def lap(w):
    print("  [%.1fs] %s" % (time.time() - T0, w), flush=True)


D = sys.argv[1]
s = socket.socket(socket.AF_UNIX)
s.connect(D + "/qmp.sock")
f = s.makefile("rw")
f.readline()


def q(c, **a):
    f.write(json.dumps({"execute": c, "arguments": a}) + "\n")
    f.flush()
    while 1:
        r = json.loads(f.readline())
        if "event" not in r:
            if "error" in r:
                raise SystemExit(r)
            return r["return"]


q("qmp_capabilities")


def h(c):
    return q("human-monitor-command", **{"command-line": c})


def shot():
    p = D + "/pa.ppm"
    q("screendump", filename=p)
    b = open(p, "rb").read()
    os.unlink(p)
    t = b.split(None, 4)[:4]
    W, H = int(t[1]), int(t[2])
    return np.frombuffer(b[-W * H * 3 :], np.uint8).reshape(H, W, 3)[:, :, 1].astype(np.int16)


pid = int(open(D + "/qemu.pid").read())
hva = int(h("gpa2hva 0").split()[-1], 16)
size = int(h("info mtree -f").count("") and q("query-memory-size-summary")["base-memory"])
m = open("/proc/%d/mem" % pid, "rb", 0)


def ram():
    m.seek(hva)
    return np.frombuffer(m.read(size), "<i2")


def go(dx, dy):
    n = max(abs(dx), abs(dy)) // 10
    for i in range(n):
        h("mouse_move %d %d" % (round(dx / n), round(dy / n)))
        time.sleep(0.03)
    time.sleep(0.5)


F = []
R = []
for dx, dy in [(-900, -900), (300, 300), (400, 100), (-300, 300), (500, -100)]:
    go(dx, dy)
    lap("moved")
    F.append(shot())
    lap("shot")
    R.append(ram())
    lap("ram")
bg = np.median(np.stack(F), axis=0).astype(np.int16)
lap("median")
cand = None
for b, r in zip(F, R):
    ys, xs = np.nonzero(b != bg)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
    print("arrow box", x0, y0, x1, y1)
    if x1 - x0 > 30 or y1 - y0 > 30 or x0 < 4 or y0 < 4:
        print("  other things changed, skipped")
        continue
    if cand is None:  # in blocks: whole-array masks of 160 MB took a minute
        i = []
        for o in range(0, len(r) - 1, 1 << 20):
            c = r[o : o + (1 << 20)]
            j = np.flatnonzero((c >= x0 - 3) & (c <= x0 + 3)) + o
            j = j[j < len(r) - 1]
            i.append(j[np.abs(r[j + 1].astype(int) - y0) <= 3])
        cand = {int(j): (int(r[j]) - int(x0), int(r[j + 1]) - int(y0)) for j in np.concatenate(i)}
    else:
        cand = {j: v for j, v in cand.items() if (int(r[j]) - int(x0), int(r[j + 1]) - int(y0)) == v}
    print("  candidates", len(cand))
for j, v in sorted((cand or {}).items())[:20]:
    print(hex(j * 2), "bias", v)
