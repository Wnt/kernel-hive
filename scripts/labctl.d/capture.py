"""labctl.d/capture.py — screendump backends: PPM->PNG conversion and the
QMP / X-root (import, xwd, x11spike) / shm capture routes `labctl shot` and `labctl assert` share.
Moved verbatim out of scripts/labctl (size-exclusions.json split, step 3).
Imports from labctl.d/common only — never from labctl.
"""

import os, shutil, subprocess

from common import cdrv, ensure_running, is_shm_tile, is_x11_tile, shm_path, x11_display, SHMSHOT

X11SPIKE = os.environ.get("LABCTL_X11SPIKE", "/data/vms/streamhost/build/target/release/x11spike")


# ---- PPM -> PNG (robust: PIL, then pnmtopng, then ffmpeg) -------------------
def ppm_to_png(ppm, png):
    try:
        from PIL import Image

        Image.open(ppm).save(png)
        return
    except Exception:
        pass
    if shutil.which("pnmtopng"):
        with open(png, "wb") as out:
            if subprocess.run(["pnmtopng", ppm], stdout=out, stderr=subprocess.DEVNULL).returncode == 0:
                return
    if shutil.which("ffmpeg"):
        if (
            subprocess.run(
                ["ffmpeg", "-y", "-i", ppm, png], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            ).returncode
            == 0
        ):
            return
    raise RuntimeError("no PPM->PNG converter worked (PIL/pnmtopng/ffmpeg)")


def capture_png(name, c, out, resume):
    if resume:
        ensure_running(c, name)
    # `or "."` is load-bearing, and its absence reads as a fleet-wide outage.
    # QEMU resolves a RELATIVE screendump path against its own cwd, not ours, so
    # a bare `out.png` (dirname "") made the dump land somewhere we never look:
    # cdrv exits 0 and prints "ok", the existence check below fails, and every
    # station answers `screendump failed: ok` while streaming perfectly.
    # capture_png_x11() below has always had this guard; this one did not.
    ppm = os.path.join(os.path.dirname(out) or ".", ".labctl-%s-%d.ppm" % (name, os.getpid()))
    r = cdrv(c["qmp"], "dump", ppm)
    if r.returncode != 0 or not os.path.exists(ppm):
        raise RuntimeError("screendump failed: %s" % (r.stderr.strip() or r.stdout.strip() or "no PPM produced"))
    try:
        ppm_to_png(ppm, out)
    finally:
        try:
            os.remove(ppm)
        except OSError:
            pass


def _x11_grab_tools():
    """The X root grabbers, best first. x11spike was a streamhost build product
    that no longer exists on the box; ImageMagick `import` (Debian imagemagick)
    and `xwd` (x11-apps) + ffmpeg are installed on labhost."""
    tools = []
    if os.path.exists(X11SPIKE):
        tools.append("x11spike")
    if shutil.which("import"):
        tools.append("import")
    if shutil.which("xwd") and shutil.which("ffmpeg"):
        tools.append("xwd")
    return tools


def capture_png_x11(name, c, out):
    """Screendump an x11-capture tile: GetImage on the X root of SH_X11_DISPLAY
    -> PNG. No QMP, no cont/resume. Tries x11spike, ImageMagick import, then
    xwd | ffmpeg; the first that writes a PNG wins."""
    disp = x11_display(c, name)
    env = dict(os.environ, DISPLAY=disp)
    tools = _x11_grab_tools()
    if not tools:
        raise RuntimeError("no X grabber on this host: install imagemagick (import) or x11-apps (xwd) + ffmpeg")
    errors = []
    tmp = os.path.join(os.path.dirname(out) or ".", ".labctl-%s-%d" % (name, os.getpid()))
    for tool in tools:
        try:
            if tool == "x11spike":
                r = subprocess.run(
                    [X11SPIKE, "capture", tmp + ".ppm"], capture_output=True, text=True, env=env, timeout=30
                )
                if r.returncode == 0 and os.path.exists(tmp + ".ppm"):
                    ppm_to_png(tmp + ".ppm", out)
                    return
            elif tool == "import":
                r = subprocess.run(
                    ["import", "-silent", "-window", "root", "png:" + out],
                    capture_output=True,
                    text=True,
                    env=env,
                    timeout=30,
                )
                if r.returncode == 0 and os.path.getsize(out) > 0:
                    return
            else:
                with open(tmp + ".xwd", "wb") as f:
                    r = subprocess.run(
                        ["xwd", "-root", "-silent"], stdout=f, stderr=subprocess.PIPE, text=False, env=env, timeout=30
                    )
                if r.returncode == 0:
                    r = subprocess.run(
                        ["ffmpeg", "-loglevel", "error", "-y", "-i", tmp + ".xwd", out],
                        capture_output=True,
                        text=True,
                        timeout=30,
                    )
                    if r.returncode == 0 and os.path.exists(out):
                        return
            err = r.stderr if isinstance(r.stderr, str) else (r.stderr or b"").decode(errors="replace")
            errors.append("%s: %s" % (tool, err.strip() or "exit %d" % r.returncode))
        except (OSError, subprocess.TimeoutExpired) as e:
            errors.append("%s: %s" % (tool, e))
        finally:
            for ext in (".ppm", ".xwd"):
                try:
                    os.remove(tmp + ext)
                except OSError:
                    pass
    raise RuntimeError("x11 capture of %s on %s failed: %s" % (name, disp, "; ".join(errors)))


def capture_png_shm(name, c, out):
    """Screendump a shm-capture tile by reading the framebuffer its emulator
    publishes (SH_SHM_PATH) -> PPM -> PNG. No QMP, no X server, no window.

    Dispatching this to the x11 path instead does not fail — x11spike happily
    captures the tile's unused SH_X11_DISPLAY and returns an all-black image
    with exit 0. That silent wrong answer is what this backend fixes."""
    fb = shm_path(c, name)
    ppm = os.path.join(os.path.dirname(out) or ".", ".labctl-%s-%d.ppm" % (name, os.getpid()))
    r = subprocess.run(["python3", SHMSHOT, fb, ppm], capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not os.path.exists(ppm):
        raise RuntimeError("shm capture failed: %s" % (r.stderr.strip() or r.stdout.strip() or "no PPM"))
    try:
        ppm_to_png(ppm, out)
    finally:
        try:
            os.remove(ppm)
        except OSError:
            pass


def capture_png_any(name, c, out, resume):
    """Screendump via whichever backend the tile actually uses.

    One dispatcher so `shot` and `assert` cannot drift apart — `assert` used to
    call the QMP path unconditionally, which cannot work on a tile that has no
    QMP monitor."""
    # A frozen guest's last frame IS its current screen, on either mechanism, so
    # `resume` stays the caller's choice rather than a requirement here: the
    # assert path deliberately passes False to compare two frames without
    # waking anything.
    if resume:
        ensure_running(c, name)
    if is_shm_tile(c, name):
        capture_png_shm(name, c, out)
    elif is_x11_tile(c):
        capture_png_x11(name, c, out)
    else:
        capture_png(name, c, out, resume=False)
