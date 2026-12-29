"""labctl exec on OpenVMS (exec_kind "ssh_vms"): one DCL command over the guest's own sshd.

Its sshd returns 0 for every command, so KH_EXEC.COM in the guest
(scripts/build-guests/openvms-exec/) prints a marker and $STATUS after the output.
The sshd also drops output that is still on its way when the client's input ends:
stdin stays open until the guest closes the session.

An odd VMS status is a success and exits 0. An even one exits with its low byte,
and stderr has the whole status.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
import uuid

RC_TIMEOUT = 124
RC_CHANNEL = 125
MAX_COMMAND = 2000


def remote(cmd: str, mark: str) -> str:
    quoted = cmd.replace('"', '""')
    return f'@SYS$MANAGER:KH_EXEC "{quoted}" "{mark}"'


def exit_code(status: int) -> int:
    if status & 1:
        return 0
    low = status & 0xFF
    return 1 if low in (0, RC_TIMEOUT, RC_CHANNEL) else low


def parse(buf: bytes, mark: str) -> tuple[bytes, int] | None:
    m = re.search(rb"(?:\r?\n)?" + mark.encode() + rb"%X([0-9A-F]{8})\r?\n", buf)
    # Its sshd puts an empty line before the first output.
    return (buf[: m.start()].removeprefix(b"\r\n"), int(m.group(1), 16)) if m else None


def run(ssh: list[str], cmd: str, timeout: float = 120.0) -> tuple[int, bytes, str]:
    """(exit code, output, diagnosis); ssh is the command line up to user@host."""
    if "\n" in cmd or "\r" in cmd or len(cmd) > MAX_COMMAND:
        return RC_CHANNEL, b"", f"the command must be one line of at most {MAX_COMMAND} characters"
    mark = "KHX_" + uuid.uuid4().hex[:12].upper() + "_"
    with tempfile.TemporaryFile() as out_file, tempfile.TemporaryFile() as err_file:
        p = subprocess.Popen([*ssh, remote(cmd, mark)], stdin=subprocess.PIPE, stdout=out_file, stderr=err_file)
        try:
            p.wait(timeout)
            late = False
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            late = True
        p.stdin.close()
        out_file.seek(0)
        err_file.seek(0)
        out, err = out_file.read(), err_file.read()
    if late:
        return RC_TIMEOUT, out, f"no exit after {timeout:.0f} s; the command may still be running"
    done = parse(out, mark)
    if done is None:
        said = err.decode(errors="replace").strip()
        return RC_CHANNEL, out, said or "the session ended before the command did"
    code = exit_code(done[1])
    return code, done[0], f"VMS status %X{done[1]:08X}" if code else ""
