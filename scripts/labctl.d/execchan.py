"""labctl.d/execchan.py — `labctl exec`: one command inside the guest, its output
and its exit code, over whichever channel the station declares (exec_kind).
Split from labctl.d/guest.py (size-exclusions.json). The contract every kind
keeps: docs/lab/EXEC-CHANNEL-SPEC.md.
"""

import os, subprocess, sys

from common import die, ensure_running, hmp, tile_conf
from guestout import run_printable, split_raw

GEXEC = "/root/gexec.py"
IRIXEXEC = os.environ.get("LABCTL_IRIXEXEC", "/root/irixexec.py")
W2KTELNETEXEC = os.environ.get("LABCTL_W2KTELNETEXEC", "/root/w2ktelnetexec.py")
TRU64EXEC = os.environ.get("LABCTL_TRU64EXEC", "/root/tru64exec.py")
SUNEXEC = os.environ.get("LABCTL_SUNEXEC", "/root/sunexec.py")
NEWSOSEXEC = os.environ.get("LABCTL_NEWSOSEXEC", "/root/newsosexec.py")
# w2kalpha's guest telnet server rides the retronet bridge vmbr-rn at its
# reserved DHCP address (the host end and the dec21143 pcap adapter are set up by
# streamhost/stations/w2kalpha/rn-tapnet.sh, called from x11-runtime.sh). labhost
# dials it over the bridge; the guest only ever replies (ESTABLISHED), so the
# W2KALPHARN-IN containment chain leaves the exec channel working. No per-tile
# host field is needed.
W2K_TELNET_HOST = "10.99.0.17"


def cmd_exec(argv):
    raw, argv = split_raw(argv)
    if len(argv) < 2:
        die('usage: labctl exec [--raw] <tile> "<cmd>"')
    return exec_raw(argv) if raw else sys.exit(run_printable(exec_raw, argv))


def exec_raw(argv):
    name = argv[0]
    c = tile_conf(name)
    # Every exec channel — in-guest ssh/warpd on a QEMU tile, the emulated
    # serial line on an x11 one — needs the guest actually executing.
    ensure_running(c, name)
    cmdline = argv[1]
    kind = c.get("exec_kind")
    port = c.get("exec_port")
    if kind == "serial_e":
        # irix: irixser/2 to the in-guest agent over MAME's -ioc2:rs232a pty.
        # There is no port — the client scrapes the pty out of MAME's fd table,
        # which is authoritative across relaunches. Extra argv is passed through
        # so operators can reach --detach / --fast / --timeout.
        r = subprocess.run(["python3", IRIXEXEC, c["dir"], cmdline, *argv[2:]])
        sys.exit(r.returncode)
    if kind == "serialcon_e":
        # tru64: the guest has NO network device, so exec rides the emulated
        # com2 that es40 already carries — a getty on /dev/tty01, lent one
        # client at a time by the tile's pumps.py over serial-exec.sock in the
        # tile dir. No port: the tile DIRECTORY is the address, which is what
        # keeps the channel stable across relaunches. Extra argv passes through
        # (--timeout).
        r = subprocess.run(["python3", TRU64EXEC, c["dir"], cmdline, *argv[2:]])
        sys.exit(r.returncode)
    if kind == "serialcsh_e":
        # newsos: like tru64's serialcon_e (getty login, sentinel-framed
        # capture, the guest's exit code) but the transport is irix's — MAME's
        # -serial0 pty scraped straight out of the emulator's fd table, no pump.
        # The guest's login shell is csh with no ksh, so newsosexec.py does
        # `exec /bin/sh` and sets PATH. No port: the station DIRECTORY is the
        # address. Extra argv passes through (--timeout).
        r = subprocess.run(["python3", NEWSOSEXEC, c["dir"], cmdline, *argv[2:]])
        sys.exit(r.returncode)
    if kind == "serial_shell":
        # hpuxvue: the checkpoint bakes a LIVE root session on the guest's
        # serial line (no getty to log in to, and Mosaic is that shell's child,
        # so the client must never end the session). One command, sentinel
        # framed, the guest's exit code; 125 when the line is wedged. The
        # station DIRECTORY is the address. Extra argv passes through
        # (--timeout).
        import hpuxvueexec

        timeout = hpuxvueexec.DEFAULT_TIMEOUT
        if "--timeout" in argv[2:]:
            timeout = float(argv[argv.index("--timeout") + 1])
        code, out, diag = hpuxvueexec.run(c["dir"], cmdline, timeout)
        sys.stdout.write(out)
        if diag:
            sys.stderr.write("labctl exec: " + diag + "\n")
        sys.exit(code)
    if kind == "serial_getty":
        # rhapsody: a getty on the guest's COM1 (`<dir>/serial.sock`), one login
        # session per command, sentinel-framed capture, the guest's exit code.
        # No agent in the guest; the tile DIRECTORY is the address. Password
        # from LABCTL_SERIAL_PASSWORD or <dir>/serial-exec.passwd (never the
        # registry). Extra argv passes through (--timeout).
        import serialexec

        user = c.get("exec_user") or "root"
        timeout = serialexec.DEFAULT_TIMEOUT
        if "--timeout" in argv[2:]:
            timeout = float(argv[argv.index("--timeout") + 1])
        code, out, diag = serialexec.run(c["dir"], user, cmdline, timeout)
        sys.stdout.write(out)
        if diag:
            sys.stderr.write("labctl exec: " + diag + "\n")
        sys.exit(code)
    if kind == "serial_sh":
        # A guest without a network: a root /bin/sh that its own startup keeps on
        # COM1 (`<dir>/serial.sock`). No login and no port; the station DIRECTORY
        # is the address. Extra argv passes through (--timeout).
        import serialsh

        timeout = serialsh.DEFAULT_TIMEOUT
        if "--timeout" in argv[2:]:
            timeout = float(argv[argv.index("--timeout") + 1])
        sys.exit(serialsh.finish(serialsh.run(c["dir"], cmdline, timeout)))
    if kind == "dz_sh" and port:
        # vax43bsd: a login on the next free line of SIMH's DZ11, whose port is
        # on the container's own loopback; mame.pid names the simulator, whose
        # network namespace is entered. Extra argv passes through (--timeout).
        import dzsh

        timeout = dzsh.DEFAULT_TIMEOUT
        if "--timeout" in argv[2:]:
            timeout = float(argv[argv.index("--timeout") + 1])
        pidfile = os.path.join(c["dir"], "mame.pid")
        sys.exit(dzsh.finish(dzsh.run(pidfile, port, c.get("exec_user") or "root", cmdline, timeout)))
    if kind == "serial_login" or (kind == "iris_serial" and port):
        # The SGI stations in Iris: a getty on the console line that Iris serves
        # inside the emulator's own network namespace, one login per command.
        # The station DIRECTORY and the port are the address. A password, if the
        # guest has one, is in <dir>/serial-exec.passwd (never the registry).
        # Extra argv passes through (--timeout). serial_login (c3700): the same
        # login over QEMU's <dir>/serial.sock.
        import irisexec

        timeout = irisexec.DEFAULT_TIMEOUT
        if "--timeout" in argv[2:]:
            timeout = float(argv[argv.index("--timeout") + 1])
        dial = irisexec.connect_unix if kind == "serial_login" else irisexec.connect
        user = c.get("exec_user") or "root"
        sys.exit(irisexec.finish(irisexec.run(c["dir"], port, user, cmdline, timeout, dial)))
    if kind == "sh_tcp" and port:
        # A root /bin/sh behind inetd, one process per call, opened with the
        # station's token. The tile's own address unless exec_host is unset
        # (a loopback SLIRP hostfwd). exec_shell "line" is an agent that takes the
        # command as one line (os2warp). Extra argv passes through (--timeout).
        import shexec

        timeout = shexec.DEFAULT_TIMEOUT
        if "--timeout" in argv[2:]:
            timeout = float(argv[argv.index("--timeout") + 1])
        try:
            token = shexec.token_for(name)
        except shexec.ChannelError as err:
            die("exec: %s" % err, shexec.RC_CHANNEL)
        framer = shexec.line_frame if c.get("exec_shell") == "line" else shexec.frame
        host = c.get("exec_host") or "127.0.0.1"
        sys.exit(shexec.finish(shexec.run(host, port, token, cmdline, timeout, framer)))
    if kind == "qga":
        # win11: QEMU's guest agent on <dir>/qga.sock, so no port and no network.
        # Runs as SYSTEM in session 0. Extra argv passes through (--timeout).
        import qgaexec

        timeout = qgaexec.DEFAULT_TIMEOUT
        if "--timeout" in argv[2:]:
            timeout = float(argv[argv.index("--timeout") + 1])
        sys.exit(qgaexec.finish(qgaexec.run(c["dir"], cmdline, timeout)))
    if kind == "telnet_su" and port:
        # nextstep: telnet as exec_user, then su.
        # Extra argv passes through (--timeout).
        import shexec
        import suexec

        timeout = shexec.DEFAULT_TIMEOUT
        if "--timeout" in argv[2:]:
            timeout = float(argv[argv.index("--timeout") + 1])
        sys.exit(shexec.finish(suexec.run(c["exec_host"], port, c["exec_user"], cmdline, timeout)))
    if kind == "warpd_e" and port:
        # real captured exec over warpd's 'E' verb (gexec.py frames the reply and
        # exits with the guest's exit code). exec_host tells gexec.py where warpd
        # listens: unset -> 127.0.0.1 (solaris' slirp hostfwd); win98se sets it to
        # the guest's bridge IP (n0 is a real tap on vmbr-rn, reached directly).
        # EXEC_TOKEN_<ID> goes along when the box has one: winxp's agent asks for it.
        import shexec

        env = {**os.environ, "GEXEC_HOST": c.get("exec_host") or "127.0.0.1"}
        try:
            env["GEXEC_TOKEN"] = shexec.token_for(name)
        except shexec.ChannelError:
            pass  # an agent without a key file takes no token
        r = subprocess.run(["python3", GEXEC, str(port), cmdline], env=env)
        sys.exit(r.returncode)
    if kind == "warpd_com":
        # The same verb on COM1, whose host end is <dir>/com1.sock (proliant380: its network is closed).
        env = {**os.environ, "GEXEC_HOST": os.path.join(c["dir"], "com1.sock")}
        sys.exit(subprocess.run(["python3", GEXEC, "0", cmdline], env=env).returncode)
    if kind == "telnet_e":
        # w2kalpha: captured exec over the guest W2K Telnet Server on the
        # host-only veth. w2ktelnetexec.py logs in (user from exec_user, blank
        # password), runs the command with errorlevel-bearing sentinels, renders
        # the VT100 console back to plain text, and exits with the guest's code.
        user = c.get("exec_user") or "Administrator"
        r = subprocess.run(
            ["python3", W2KTELNETEXEC, W2K_TELNET_HOST, cmdline],
            env={**os.environ, "W2K_USER": user},
        )
        sys.exit(r.returncode)
    if kind == "telnet_unix_e" and port:
        # Captured exec over an in-guest UNIX telnetd. sunexec.py logs in (user
        # from exec_user), runs the command bracketed by unique markers, prints
        # stdout+stderr and exits with the guest's code. Two stations:
        #   sunos414 — SLIRP, reached at 127.0.0.1:<exec_port> through the
        #     hostfwd the launcher (re-)adds on every start; csh; no password.
        #   beos     — a real tap on vmbr-rn, so exec_host is the guest's own
        #     bridge IP and exec_port is a plain :23 (no hostfwd, no slirp);
        #     bash, so the exit code is $?; and its telnetd DOES want a
        #     password.
        #   aix432   — like beos (tap on vmbr-rn at 10.99.0.28:23, ksh so the
        #     exit code is $?, password from the station dir) plus
        #     exec_subshell: AIX's ksh IS the login shell, so a bare `exit N`
        #     would end the session and surface as a channel fault.
        # The password is read from the STATION DIR (<dir>/telnet-exec.passwd,
        # written by the launcher from the gitignored registry/local.env), never
        # from the committed registry — same rule as serial_getty's
        # serial-exec.passwd. LABCTL_TELNET_PASSWORD overrides for a one-off.
        user = c.get("exec_user") or "root"
        host = c.get("exec_host") or "127.0.0.1"
        env = {**os.environ, "SUN_USER": user}
        if c.get("exec_shell") == "sh":
            env["SUN_RC"] = "$?"
        if c.get("exec_subshell"):
            env["SUN_SUBSHELL"] = "1"
        pw = os.environ.get("LABCTL_TELNET_PASSWORD")
        if pw is None:
            pwfile = os.path.join(c["dir"], "telnet-exec.passwd")
            try:
                with open(pwfile) as fh:
                    pw = fh.read().strip()
            except OSError:
                pw = None
        if pw is not None:
            env["SUN_PASS"] = pw
        # Keep the guest AWAKE for the whole call. ensure_running() above thaws a
        # guest the daemon idle-paused, but the daemon's reconciler re-asserts
        # that pause ~60 s after the last visitor -- and on a TCG station a
        # telnet login plus one command can easily outlive that window, which
        # looks exactly like a broken exec channel: the socket connects, the
        # login banner never arrives, and the client times out on an empty read.
        # So re-issue `cont` while the client runs. Bounded by the client's own
        # timeouts, and a no-op on a guest that is already running.
        proc = subprocess.Popen(["python3", SUNEXEC, host, str(port), cmdline], env=env)
        qmp = c.get("qmp")
        while True:
            try:
                sys.exit(proc.wait(timeout=15))
            except subprocess.TimeoutExpired:
                if qmp:
                    try:
                        hmp(qmp, "cont", timeout=10)
                    except Exception:
                        pass
    if kind in ("ssh", "ssh_vms") and port:
        user = c.get("exec_user") or "root"
        key = c.get("exec_key")
        cmd = [
            "ssh",
            "-p",
            str(port),
            "-o",
            "StrictHostKeyChecking=no",
            "-o",
            "UserKnownHostsFile=/dev/null",
            "-o",
            "ConnectTimeout=10",
        ]
        if key:
            cmd += ["-i", key]
        if kind == "ssh_vms":
            import shexec
            import vmsexec

            sys.exit(shexec.finish(vmsexec.run([*cmd, "-q", "-o", "BatchMode=yes", f"{user}@127.0.0.1"], cmdline)))
        cmd += ["%s@127.0.0.1" % user, cmdline]
        r = subprocess.run(cmd, capture_output=True, text=True)
        sys.stdout.write(r.stdout)
        if r.stderr:
            sys.stderr.write(r.stderr)
        sys.exit(r.returncode)
    # no wired exec channel — print tile-specific alternatives
    alt = [
        "This tile has NO exec channel (no live ssh; warpd is a fire-and-forget pointer agent with no exec/E verb).",
        "Alternatives:",
        '  * labctl sh %s "<cmd>"   (BLIND — types into console, no capture)' % name,
    ]
    if name == "solaris":
        alt.append("  * labctl clone solaris <N>  then: ssh -p $((2300+N)) root@127.0.0.1 '<cmd>'  (clone has ssh 22)")
    alt.append(
        "  * to add a live ssh channel safely: qmp_hmp.py <qmp> "
        "'hostfwd_add net0 tcp:127.0.0.1:<port>-:22' (adds to the "
        "EXISTING -netdev user; does NOT change the device set) — "
        "requires sshd running in the guest."
    )
    die("\n".join(alt))
