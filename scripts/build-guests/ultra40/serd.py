#!/usr/bin/env python3
"""serd.py <dir>: hold the rig's serial port open, log it, pass on what comes to ser.in. Ends with the rig."""

import os
import select
import socket
import sys


def main() -> int:
    rig = sys.argv[1]
    port = socket.socket(socket.AF_UNIX)
    port.connect(rig + "/serial.sock")
    path = rig + "/ser.in"
    if os.path.exists(path):
        os.unlink(path)
    typed = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    typed.bind(path)
    with open(rig + "/serial.log", "ab", buffering=0) as log:
        while True:
            for sock in select.select([port, typed], [], [])[0]:
                data = sock.recv(65536)
                if sock is typed:
                    port.sendall(data)
                elif data:
                    log.write(data)
                else:
                    return 0


if __name__ == "__main__":
    sys.exit(main())
