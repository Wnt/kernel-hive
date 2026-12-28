#!/usr/bin/python
# kh-listen: inetd's part for a guest that has no inetd (Python 2.3 and later 2.x).
# One kh-exec per call, with the socket as stdin, stdout and stderr. It answers
# labhost's address on the retronet only. Start it as root: setsid python kh-listen.py
import os, signal, socket

LABHOST = "10.99.0.1"
AGENT = "/usr/local/sbin/kh-exec"

os.chdir("/")
for fd in range(256):  # nothing of the starter's stays open, sockets included
    try:
        os.close(fd)
    except OSError:
        pass
os.open("/dev/null", os.O_RDWR)
os.dup(0)
os.dup(0)
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("", 7788))
s.listen(5)
while 1:
    try:
        c, peer = s.accept()
    except socket.error:
        continue
    if peer[0] == LABHOST:
        pid = os.fork()
        if pid == 0:
            if os.fork():  # init adopts the call, so no zombie stays
                os._exit(0)
            os.setsid()
            for fd in 0, 1, 2:
                os.dup2(c.fileno(), fd)
            for fd in range(3, 256):
                try:
                    os.close(fd)
                except OSError:
                    pass
            # Python ignores SIGPIPE and the shell would inherit that.
            signal.signal(signal.SIGPIPE, signal.SIG_DFL)
            os.execv("/bin/sh", ["sh", AGENT])
        os.waitpid(pid, 0)
    c.close()
