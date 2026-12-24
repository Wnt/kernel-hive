"""The bell of a machine that takes its phone line as sound: a switch on its emulator's
control socket (mame-ctlsock.patch), held down while the bell would ring."""

from __future__ import annotations

import socket


class Bell:
    def __init__(self, path: str, port: str, field: str) -> None:
        self.path, self.port, self.field = path, port, field
        self.conn: socket.socket | None = None
        self.seq = 0

    def __call__(self, on: bool) -> None:
        for _ in range(2):  # once more on a new connection: the emulator may have been restarted
            try:
                if self.conn is None:
                    self.conn = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    self.conn.settimeout(0.2)
                    self.conn.connect(self.path)
                    self.conn.setblocking(False)
                self.seq += 1
                self.conn.sendall(f"{self.seq} KEY {int(on)} {self.port} {self.field}\n".encode("ascii"))
                self._forget_answers()
                return
            except OSError:
                self.close()

    def _forget_answers(self) -> None:
        """Nobody reads them; a full buffer would end the ringing."""
        try:
            while self.conn.recv(4096):
                pass
        except BlockingIOError:
            pass

    def close(self) -> None:
        if self.conn is not None:
            self.conn.close()
            self.conn = None
