#!/usr/bin/env python3
"""kh-serial.py: the program that keeps labctl's shell on COM1 of Linux 0.12.

Prints it as lines to type at the guest's shell: there is no compiler, no mknod
and no network in that root filesystem, but bash's `echo -e` and dd are there.
The program is a ZMAGIC a.out, the only format 0.12 runs: a 1 KB header block,
then i386 code linked at address 0. In C it would be

    mknod("/dev/ttys1", S_IFCHR | 0600, 0x0440);   (fails when it is there)
    setsid();                      so that ^C on the line reaches the command
    close(0..2); open("/dev/ttys1", O_RDWR); dup(0); dup(0);
    execve("/bin/sh", {"sh", "-c", START, 0}, {0});
"""

import struct
import sys

# Without -nolineediting bash 1.x would redraw every typed line. HISTFILE: this
# shell must not touch root's history, which is the visitor's.
START = (
    "PATH=/bin:/usr/bin:/etc HOME=/ PS1= PS2= HISTFILE=/dev/null TERM=dumb;"
    "export PATH HOME PS1 PS2 HISTFILE TERM;stty isig -echo;exec /bin/sh -nolineediting"
)
PER_LINE = 40


def program() -> bytes:
    calls = [(14, "dev", 0o020600, 0x0440), (66, 0, 0, 0)]
    calls += [(6, fd, 0, 0) for fd in range(3)]
    calls += [(5, "dev", 2, 0), (41, 0, 0, 0), (41, 0, 0, 0), (11, "sh", "argv", "envp"), (1, 1, 0, 0)]
    # Each call: mov eax,n; mov ebx,a; mov ecx,b; mov edx,c; int 0x80.
    base = len(calls) * 22
    data, at = b"", {}

    def put(name: str, raw: bytes) -> None:
        nonlocal data
        at[name] = base + len(data)
        data += raw

    put("dev", b"/dev/ttys1\0")
    put("sh", b"/bin/sh\0")
    put("c", b"-c\0")
    put("start", START.encode() + b"\0")
    put("argv", struct.pack("<4I", at["sh"], at["c"], at["start"], 0))
    at["envp"] = at["argv"] + 12
    code = b""
    for call in calls:
        eax, ebx, ecx, edx = (at.get(v, v) for v in call)
        code += struct.pack("<BIBIBIBIBB", 0xB8, eax, 0xBB, ebx, 0xB9, ecx, 0xBA, edx, 0xCD, 0x80)
    assert len(code) == base
    return code + data


def octal(raw: bytes) -> str:
    """For echo -e in single quotes; three digits always, so nothing runs together."""
    return "".join(chr(b) if b < 128 and (chr(b).isalnum() or chr(b) in " -/=;.:") else f"\\{b:03o}" for b in raw)


def lines(path: str) -> list[str]:
    text = program()
    header = struct.pack("<8I", 0o413, len(text), 0, 0, 0, 0, 0, 0)
    out = [f"echo -n -e '{octal(header)}' >{path}", f"echo -n -e '{octal(text[:PER_LINE])}' >/tmp/t"]
    out += [f"echo -n -e '{octal(text[i : i + PER_LINE])}' >>/tmp/t" for i in range(PER_LINE, len(text), PER_LINE)]
    return out + [f"dd if=/tmp/t of={path} bs=1024 seek=1", "rm /tmp/t", f"chmod 700 {path}"]


if __name__ == "__main__":
    print("\n".join(lines(sys.argv[1])))
