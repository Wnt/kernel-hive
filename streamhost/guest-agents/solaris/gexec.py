#!/usr/bin/env python3
# gexec.py <port> <cmd...>  -- host-side client for warpd's 'E' exec verb.
# Connects to warpd on <host>:<port> and sends 'E <cmd...>', reads the framed reply
#     O <base64 stdout+stderr>\n X <exitcode>\n .\n
# prints the guest stdout/stderr verbatim, and exits with the guest's exit code.
# labctl calls: python3 /root/gexec.py <port> <cmd...>
#
# host: $GEXEC_HOST, default 127.0.0.1. The default is the slirp-hostfwd case
# (solaris: 127.0.0.1:<port> forwards to the guest's :7777). win98se has no
# slirp — it is a real bridged NIC on vmbr-rn, so labctl passes GEXEC_HOST set to
# the guest's own bridge IP (exec_host in the registry) and <port> is the guest's
# actual listen port (7788), reached directly. See docs/lab/retronet/ICQ-STATION.md.
#
# A host that starts with "/" is a unix socket: the guest's serial line (proliant380, warpd_com).
#
# $GEXEC_TOKEN, when set, is sent first as 'K <token>': warpnet.c asks for it in a
# guest that has a key file. Exit 124 = no answer in time, 125 = the channel failed.
import socket, sys, base64, os


def fail(rc, why):
    sys.stderr.write("labctl exec: " + why + "\n")
    sys.exit(rc)


if len(sys.argv) < 3:
    sys.stderr.write("usage: gexec.py <port> <cmd...>\n")
    sys.exit(2)
port = int(sys.argv[1])
cmd = " ".join(sys.argv[2:])
host = os.environ.get("GEXEC_HOST", "127.0.0.1")
token = os.environ.get("GEXEC_TOKEN")
if "\n" in cmd or "\r" in cmd:
    fail(125, "the command must be one line")
buf = b""
try:
    if host.startswith("/"):
        s = socket.socket(socket.AF_UNIX)
        s.connect(host)
        s.settimeout(0.3)
        try:  # what an earlier caller did not wait for
            while s.recv(65536):
                pass
        except socket.timeout:
            pass
        s.sendall(b"\n")
    else:
        s = socket.create_connection((host, port), 25)
except OSError as err:
    fail(125, "%s:%d: %s" % (host, port, err))
s.settimeout(130)
try:
    if token:
        s.sendall(("K " + token + "\n").encode())
    s.sendall(("E " + cmd + "\n").encode())
    while b"\n.\n" not in buf:
        d = s.recv(65536)
        if not d:
            fail(125, "the connection closed before the command ended")
        buf += d
    s.close()
except socket.timeout:
    fail(124, "no exit after 130 s; the command may still be running")
except OSError as err:
    fail(125, "%s:%d: %s" % (host, port, err))
out = b""
rc = 0
for line in buf.split(b"\n"):
    if line == b".":
        break
    if line.startswith(b"O "):
        out = base64.b64decode(line[2:])
    elif line.startswith(b"X "):
        try:
            rc = int(line[2:])
        except ValueError:
            rc = 1
sys.stdout.buffer.write(out)
sys.stdout.flush()
sys.exit(rc)
