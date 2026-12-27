#!/usr/bin/env python3
"""serial-run.py SOCKET TIMEOUT < script: run a sh script as root over the guest's serial console, print its output."""

import binascii
import re
import socket
import sys
import time

line = socket.socket(socket.AF_UNIX)
line.connect(sys.argv[1])
line.settimeout(0.3)
seen = b""


def read() -> None:
    global seen
    try:
        data = line.recv(65536)
    except TimeoutError:
        return
    if not data:
        sys.exit("EOF")
    seen += data


def wait(pattern: bytes, seconds: float) -> re.Match[bytes] | None:
    end = time.time() + seconds
    while time.time() < end:
        if found := re.search(pattern, seen):
            return found
        read()
    return None


def put(text: bytes) -> None:
    line.sendall(text + b"\r")


put(b"")
put(b"")
prompt = wait(rb"(ogin: ?$|[#$] ?$)", 20)
if not prompt:
    sys.exit(f"no prompt: {seen[-300:]!r}")
if b"ogin" in prompt.group(0):
    seen = b""
    put(b"root")
    if not wait(rb"[#$] ?$", 60):
        sys.exit(f"login: {seen[-300:]!r}")
seen = b""
put(b"stty -echo; PS1='# '; PS2=; cat > /tmp/_t.uu <<'ENDOFT'")
time.sleep(0.6)
script = sys.stdin.buffer.read()
body = [binascii.b2a_uu(script[i : i + 45], backtick=True).rstrip(b"\n") for i in range(0, len(script), 45)]
for number, text in enumerate([b"begin 644 /tmp/_t.sh", *body, b"`", b"end", b"ENDOFT"]):
    put(text)
    time.sleep(0.02)
    if number % 15 == 0:
        time.sleep(0.2)
        read()
time.sleep(0.5)
read()
seen = b""
# the quotes keep the two marks out of an echo of this line
put(b"uudecode /tmp/_t.uu; rm -f /tmp/_t.uu; echo STA''RTX; sh /tmp/_t.sh 2>&1; echo EN''DX; rm -f /tmp/_t.sh")
done = wait(rb"ENDX", float(sys.argv[2]))
print(seen.split(b"STARTX", 1)[-1].split(b"ENDX")[0].decode("latin-1").replace("\r", "").strip())
if not done:
    sys.exit("*** TIMEOUT")
