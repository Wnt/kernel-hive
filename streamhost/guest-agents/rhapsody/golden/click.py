"""click.py <clone dir> X,Y ... : click at places of the guest's screen through the kh-ramabs socket (sN waits N
seconds, mX,Y only moves there, dX,Y is a double click)."""

import socket, sys, time

s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1] + "/ptr.sock")
s.settimeout(3)
n = 0


def send(line):
    """One command, and the device's answer to it."""
    global n
    n += 1
    s.sendall(b"%d %s\n" % (n, line.encode()))
    got = b""
    while b"\n%d " % n not in b"\n" + got or not got.endswith(b"\n"):
        got += s.recv(4096)
    return got.decode().strip().split("\n")[-1]


time.sleep(1)
for a in sys.argv[2:]:
    if a[0] == "s":
        time.sleep(float(a[1:]))
        continue
    x, y = a.lstrip("md").split(",")
    print(send("MOVEA %s %s" % (x, y)))
    if a[0] == "m":
        continue
    time.sleep(0.25)
    send("DOWN1")
    time.sleep(0.08)
    print(send("UP1"))
    if a[0] == "d":
        time.sleep(0.1)
        send("DOWN1")
        time.sleep(0.08)
        send("UP1")
    time.sleep(0.4)
