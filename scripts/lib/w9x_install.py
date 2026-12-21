"""w9x_install.py — put the AutoIt UI agent onto a Win9x guest (scripts/dev/w9x-ui.py `install`, `up`).

Split from the tool for the file-size budget. Every function takes the tool module as `ui`
(its key/type verbs, `text`, `die` and the guest paths), so this file has no second copy of them.
"""

import os
import subprocess
import sys
import time

AUTOIT_URL = "https://www.autoitscript.com/autoit3/files/archive/autoit/autoit-v3.2.12.1-setup.exe"
AUTOIT_SHA256 = "a3efcf49b90d96b23cd30b2d4cb57cd47268fd46839e5a167b45fe0e3a153f93"
AUTOIT_CACHE = "/var/cache/w9x-ui/autoit-v3.2.12.1-setup.exe"
# The interpreter is ONE file. The installer's AutoIt3A.exe is the ANSI build, the one its
# own setup installs as AutoIt3.exe on Win9x.
AUTOIT_MEMBER = "AutoIt3A.exe"
AUTOIT_MEMBER_SHA256 = "7375c0542db308d39e53ce28d99d3d28c90ca5c67c095dd001b1fbdade703ad6"


def autoit_exe(setup: str | None, die) -> bytes:
    """AutoIt v3.2.12.1 (the last release that runs on Win9x): its ANSI interpreter, taken
    out of the hash-checked installer with 7z. Nothing is installed in the guest."""
    import hashlib

    setup = setup or AUTOIT_CACHE
    if not os.path.exists(setup):
        os.makedirs(os.path.dirname(setup), exist_ok=True)
        subprocess.check_call(["curl", "-fsSL", "-m", "300", "-o", setup + ".part", AUTOIT_URL])
        os.rename(setup + ".part", setup)
    with open(setup, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()
    if got != AUTOIT_SHA256:
        die(f"{setup}: sha256 {got}, expected {AUTOIT_SHA256}")
    exe = subprocess.check_output(["7z", "e", "-so", setup, AUTOIT_MEMBER], stderr=subprocess.DEVNULL)
    if hashlib.sha256(exe).hexdigest() != AUTOIT_MEMBER_SHA256:
        die(f"{AUTOIT_MEMBER} in {setup} is not the expected file")
    return exe


def run_box(ui, t, line: str):
    """Start a program from Start > Run with real keys: the one way in that needs no agent."""
    ui.do_key(t, ["meta_l+r"])
    time.sleep(2.5)
    ui.do_type(t, [line])
    ui.do_key(t, ["ret"])


def wait_agent(t, tries: int = 30) -> bool:
    for _ in range(tries):
        try:
            t.agent("ping", timeout=5)
            return True
        except OSError:
            time.sleep(1.5)
    return False


def do_install(ui, t, a: list[str]):
    """The agent onto a guest that has none. The interpreter and the agent are put on a CD
    and started FROM it with one Start > Run line; the agent then copies itself to C:\\KHUI,
    registers under HKLM\\...\\Run and restarts from there. Needs only the desktop and an
    empty CD drive (D:): no exec channel and no batch file, because any DOS box, hidden or
    not, can wedge a VBEMP display into stripes. A checkpoint captured afterwards restores
    with the agent listening."""
    try:
        print(ui.text(t.agent("ping", timeout=5)).rstrip() + "  (already installed)")
        return
    except OSError:
        pass
    import shutil
    import tempfile

    exe = autoit_exe(a[0] if a else None, ui.die)
    here = os.path.dirname(os.path.realpath(ui.__file__))
    src = os.path.join(here, "..", "..", "streamhost", "guest-agents", "win9x")
    tool = os.path.join(here, "guest-cd.py")
    kit = tempfile.mkdtemp(prefix="w9x-ui-kit-")
    try:
        with open(os.path.join(kit, "AUTOIT3.EXE"), "wb") as fh:
            fh.write(exe)
        for name in ("khui", "khlib"):
            with open(os.path.join(src, name + ".au3"), "rb") as fh:
                body = fh.read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            with open(os.path.join(kit, name.upper() + ".AU3"), "wb") as fh:
                fh.write(body)
        t.qmp_close()
        subprocess.check_call([sys.executable, tool, "insert", "--qmp", t.qmp_path, kit], stdout=subprocess.DEVNULL)
        time.sleep(4)
        run_box(ui, t, "D:\\AUTOIT3.EXE D:\\KHUI.AU3")
        if not wait_agent(t):
            ui.die("the agent did not start from the CD; look at the framebuffer (shot)")
        out = ui.text(t.agent("selfinstall")).strip()
        if out != "OK":
            ui.die(f"selfinstall: {out}")
        time.sleep(2)
        if not wait_agent(t):
            ui.die("the agent did not come back from C:\\KHUI; look at the framebuffer (shot)")
        where = ui.text(t.agent("eval", ["@ScriptFullPath"])).strip()
        if not where.upper().startswith(ui.GUEST_AGENT_DIR):
            ui.die(f"the agent still runs from {where}")
        t.qmp_close()
        subprocess.call([sys.executable, tool, "eject", "--qmp", t.qmp_path], stdout=subprocess.DEVNULL)
    finally:
        shutil.rmtree(kit, ignore_errors=True)
    print(ui.text(t.agent("ping", timeout=5)).rstrip())


def do_up(ui, t, a: list[str]):
    """Start an installed agent that is not answering (it normally autostarts at boot).
    From Start > Run, not the exec channel: an exec `start` child inherits the channel's
    open output file."""
    try:
        print(ui.text(t.agent("ping", timeout=5)).rstrip())
        return
    except OSError:
        pass
    run_box(ui, t, f"{ui.AUTOIT_EXE} {ui.GUEST_AGENT_DIR}\\KHUI.AU3")
    if not wait_agent(t):
        ui.die(f"no answer on :{ui.AGENT_PORT} -- is the agent installed (`install`)? look at the framebuffer")
    print(ui.text(t.agent("ping", timeout=5)).rstrip())
