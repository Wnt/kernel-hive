#!/usr/bin/env python3
"""Put exec_kind "sh_tcp" into a RUNNING old-Linux station, without a file transfer.

Runs on labhost as root, on the live station as restored from its checkpoint; the
station's own scripts/build-guests/<id>/enable-exec.sh calls it. A rehearsal clone
is reached with --qmp/--host/--port. Contract: docs/lab/EXEC-CHANNEL-SPEC.md.

1. Bootstrap: one short line starts a listener. It goes in at a text console
   (typed over QMP, with the echo off, then logged out) or over the guest's telnetd.
2. Everything else goes through the channel itself: the real kh-exec.sh, the inetd
   line, the boot hook. Then it is read back and compared.
Safe to run again: a station whose channel answers skips step 1.

The token comes from EXEC_TOKEN_<ID> in the box-side registry/local.env (KH_EXEC_TOKEN
overrides it), and the root password, where a login is needed, from KH_ROOT_PASS or
<ID>_ROOT_PASS there. Do not add a password to local.env that is an ordinary word: the
push gate refuses every text that has a value of that file in it.
Not done here: `checkpoint-guard recapture` and `scripts/dev/exec-accept.sh`.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import os
import re
import socket
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/labctl.d"), str(ROOT / "scripts/lib")]

import shexec  # noqa: E402
from guest_wake import WakeLease, wake  # noqa: E402

AGENT = ROOT / "streamhost/guest-agents/unix-inetd/kh-exec.sh"
LISTENER = ROOT / "streamhost/guest-agents/unix-inetd/kh-listen.py"
QMP_TYPE = ROOT / "scripts/dev/qmp-type.py"
SUNEXEC = ROOT / "streamhost/guest-agents/sunos414/sunexec.py"
PORT = 7788
GUEST_AGENT = "/usr/local/sbin/kh-exec"
GUEST_LISTENER = "/usr/local/sbin/kh-listen.py"
OWN_CONF = "/etc/kh-exec.conf"


def die(msg: str) -> None:
    sys.exit("enable-exec: " + msg)


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def local_env(key: str) -> str:
    try:
        for line in Path(shexec.LOCAL_ENV).read_text(errors="replace").splitlines():
            name, sep, value = line.strip().partition("=")
            if sep and name == key:
                return value.strip().strip("\"'")
    except OSError as err:
        die(f"cannot read {shexec.LOCAL_ENV}: {err}")
    die(f"no {key} in {shexec.LOCAL_ENV}")
    return ""


def bootstrap_line(token: str) -> str:
    """No shebang and no quotes: every shifted key is one a console can lose."""
    return (
        "umask 077; mkdir -p /usr/local/sbin; cd /usr/local/sbin; "
        f"echo 'read t; [ \"$t\" = {token} ] || exit; echo KHX1; exec /bin/sh' > kh-exec; "
        "grep khexec /etc/services > /dev/null || echo khexec 7788/tcp >> /etc/services; "
        f"echo khexec stream tcp nowait root /bin/sh sh {GUEST_AGENT} > {OWN_CONF}; "
        f"/usr/sbin/inetd {OWN_CONF}"
    )


def python_bootstrap_line() -> str:
    """No inetd in the guest: Python takes one connection and runs what it is sent.

    Open for the seconds until send_python() connects; the bridge filter lets
    only labhost reach the port (EXEC-CHANNEL-SPEC.md, S2).
    """
    code = f"import socket;s=socket.socket();s.bind(('',{PORT}));s.listen(1);exec s.accept()[0].makefile().read()"
    return f'setsid python -c "{code}" < /dev/null > /dev/null 2>&1 &'


def send_python(a: argparse.Namespace, token: str) -> None:
    files = {GUEST_AGENT: AGENT.read_text().replace("@TOKEN@", token), GUEST_LISTENER: LISTENER.read_text()}
    code = f"""import os
os.umask(077)
if not os.path.isdir("/usr/local/sbin"): os.makedirs("/usr/local/sbin")
for name, text in {files!r}.items():
    f = open(name, "w"); f.write(text); f.close(); os.chmod(name, 0700)
os.execv("/usr/bin/python", ["python", "{GUEST_LISTENER}"])
"""
    deadline = time.monotonic() + 30
    while True:
        try:
            with socket.create_connection((a.host, a.port), 5) as c:
                c.sendall(code.encode())
                c.shutdown(socket.SHUT_WR)
                c.settimeout(5)
                with contextlib.suppress(OSError):
                    c.recv(1)  # returns when the listener has closed this socket
            return
        except OSError as err:
            if time.monotonic() > deadline:
                die(f"the bootstrap does not listen: {err}")
            time.sleep(1)


def install_script(token: str, a: argparse.Namespace) -> str:
    agent = AGENT.read_text().replace("@TOKEN@", token)
    if token not in agent:
        die(f"{AGENT} has no @TOKEN@")
    line = f"khexec\tstream\ttcp\tnowait.400\troot\t{GUEST_AGENT}\tkh-exec"
    out = f"""umask 077
cat >{GUEST_AGENT}.new <<'KHEOF' || exit 1
{agent}KHEOF
chmod 700 {GUEST_AGENT}.new && mv -f {GUEST_AGENT}.new {GUEST_AGENT} || exit 1
"""
    if a.inetd == "python":
        return out
    if a.inetd == "shared":
        # The guest's inetd runs already: one more line in its own file.
        return (
            out
            + f"""grep -v '^khexec' /etc/inetd.conf >/etc/inetd.conf.new; echo '{line}' >>/etc/inetd.conf.new
cat /etc/inetd.conf.new >/etc/inetd.conf; rm -f /etc/inetd.conf.new {OWN_CONF}
"""
        )
    return (
        out
        + f"""echo '{line}' >{OWN_CONF}
grep '{OWN_CONF}' {a.boot} >/dev/null || echo '[ -x {GUEST_AGENT} ] && /usr/sbin/inetd {OWN_CONF}' >>{a.boot}
"""
    )


# The listener re-reads its file a moment after this call has ended, so the
# call's own connection is not cut. Only the inetd that serves us is signalled.
RELOAD = """p=`ps ax | grep '[i]netd%s *$' | awk '{print $1}'`;
echo "$p" | grep '^[0-9][0-9]*$' >/dev/null || { echo "inetd: $p"; exit 1; }
(sleep 2; kill -HUP $p) >/dev/null 2>&1 &"""


def type_at_console(a: argparse.Namespace, line: str, password: str) -> None:
    qt = load(QMP_TYPE)
    q = qt.Qmp(a.qmp)
    wake(q.execute, a.station)

    def press(combo: str) -> None:
        # QMP's own send-key, held long enough for the modifier to be seen.
        parts = [{"type": "qcode", "data": k} for k in combo.split("-")]
        q.cmd({"execute": "send-key", "arguments": {"keys": parts, "hold-time": 60}})

    def keys(*names: str) -> None:
        for k in names:
            press(k)
            time.sleep(0.4)

    def text(s: str) -> None:
        for ch in s:
            press(qt.key_for(ch))
            time.sleep(0.12)
        keys("ret")

    def shot() -> bytes:
        with tempfile.TemporaryDirectory() as d:
            return qt.dump_screen(q.s, q._readline, Path(d) / "s.ppm").read_bytes()

    before = shot()
    keys(f"ctrl-alt-f{a.vt}")
    time.sleep(3)
    # A fresh prompt first: anything already typed at this getty is thrown away.
    keys("ctrl-u", "ret")
    time.sleep(4)
    keys("ret")
    time.sleep(3)
    if a.login:
        text("root")
        time.sleep(3)
        text(password)
        time.sleep(5)
    text("unset HISTFILE; stty -echo")
    time.sleep(1)
    text(line)
    time.sleep(3)
    # A login shell logs out; the bare one would print "exit" on the console it leaves.
    text("clear; exit" if a.login else "clear; kill -9 $$")
    time.sleep(3)
    # X takes the first free console at its start, so its number can differ per boot.
    for vt in dict.fromkeys((a.x_vt, 7, 2, 8)):
        if vt == a.vt:
            continue
        keys(f"ctrl-alt-f{vt}")
        time.sleep(3)
        after = shot()
        changed = sum(x != y for x, y in zip(before, after, strict=False)) / len(before)
        if len(after) == len(before) and changed < 0.05:
            print(f"the desktop is back on console {vt} ({changed:.2%} of the picture's bytes differ)")
            return
    die("the desktop did not come back as it was; look at the screen")


def over_telnet(a: argparse.Namespace, line: str) -> None:
    # The guest's own inetd is running, so no second one is started.
    line = line.rsplit("; ", 2)[0]
    row = f"khexec stream tcp nowait root /bin/sh sh {GUEST_AGENT}"
    line += f"; grep khexec /etc/inetd.conf > /dev/null || echo {row} >> /etc/inetd.conf"
    # In this process, not as a subprocess: the token must not show in `ps`.
    sunexec = load(SUNEXEC)
    sunexec.RC_EXPR = "$?"
    t = sunexec.Telnet(a.host, a.telnet_port)
    t.login("root")
    rc = t.run(f"unset HISTFILE; {line}; killall -HUP inetd")[1]
    if rc:
        die(f"telnet bootstrap failed (rc {rc})")


def answers(a: argparse.Namespace, token: str) -> bool:
    return shexec.run(a.host, a.port, token, "exit 7", 20)[0] == 7


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--station", required=True)
    ap.add_argument("--qmp", help="default: the station's qmp.sock")
    ap.add_argument("--host", required=True, help="the guest's retronet address (or 127.0.0.1 on a clone)")
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--via", choices=("console", "telnet"), default="console")
    ap.add_argument("--telnet-port", type=int, default=23)
    ap.add_argument("--vt", type=int, default=2, help="console with a login prompt")
    ap.add_argument("--no-login", dest="login", action="store_false", help="a root shell waits at --vt")
    ap.add_argument("--x-vt", type=int, default=7, help="console the desktop is on (tried first)")
    ap.add_argument("--inetd", choices=("own", "shared", "python"), default="own")
    ap.add_argument("--boot", help="boot script that starts our inetd (--inetd own)")
    a = ap.parse_args()
    a.qmp = a.qmp or f"/data/vms/streamhost/stations/{a.station}/qmp.sock"
    if a.inetd == "own" and not a.boot:
        die("--inetd own needs --boot")
    token = shexec.token_for(a.station)
    if not re.fullmatch(r"[a-z0-9]{8,64}", token):
        die("the token must be 8 to 64 lower-case letters and digits (it is typed at a console)")

    with WakeLease(a.station):
        wake(load(QMP_TYPE).Qmp(a.qmp).execute, a.station)
        shexec.CONNECT_TIMEOUT = 6.0
        if answers(a, token):
            print("the channel answers already; refreshing the files")
        elif a.via == "telnet":
            over_telnet(a, bootstrap_line(token))
        elif a.inetd == "python":
            type_at_console(a, python_bootstrap_line(), "")
            send_python(a, token)
        else:
            key = re.sub(r"[^A-Z0-9]", "_", a.station.upper()) + "_ROOT_PASS"
            type_at_console(a, bootstrap_line(token), os.environ.get("KH_ROOT_PASS") or local_env(key))
        shexec.CONNECT_TIMEOUT = 25.0
        if not answers(a, token):
            die("the bootstrap did not open the channel; look at the screen before a second try")

        def guest(cmd: str) -> bytes:
            rc, out, diag = shexec.run(a.host, a.port, token, cmd)
            if rc:
                die(f"rc {rc} {diag}: {out[-300:]!r}")
            return out

        reload = RELOAD % ("" if a.inetd == "shared" else ".*kh-exec.conf")
        guest(install_script(token, a) + ("" if a.inetd == "python" else reload))
        time.sleep(4)
        if a.inetd == "python" and guest(f"cat {GUEST_LISTENER}").decode() != LISTENER.read_text():
            die("an older kh-listen.py is running; reset the station and run this again")
        if guest(f"cat {GUEST_AGENT}").decode() != AGENT.read_text().replace("@TOKEN@", token):
            die(f"{GUEST_AGENT} in the guest differs from the repository's")
        shown = guest(f"ls -l {GUEST_AGENT}; grep khexec /etc/services /etc/inetd.conf {OWN_CONF} 2>/dev/null; id")
        print(shown.decode(), end="")
    print(f"enable-exec: {a.station} answers on {a.host}:{a.port}. Next: checkpoint-guard recapture, exec-accept.sh")
    return 0


if __name__ == "__main__":
    sys.exit(main())
