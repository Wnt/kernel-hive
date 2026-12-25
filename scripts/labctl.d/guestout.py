"""labctl.d/guestout.py — what `labctl exec` does to a guest's output before it
reaches a terminal: text stays text, every other control character is shown as
an escape (`\\x1b`) instead of being acted on. `labctl exec --raw` skips it for
a caller that needs the guest's exact bytes.

This module must NEVER import from labctl (see common.py).
"""

import codecs, os, re, sys, threading

# Kept: newline, tab, and CR as half of CRLF. Escaped: the other C0 and C1
# controls, DEL, a lone CR (it redraws the line), and the marks that reorder text.
_CONTROL = re.compile("\r(?!\n)|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u061c\u200e\u200f\u2028-\u202e\u2066-\u2069]")


def _show(m):
    n = ord(m.group())
    return "\\x%02x" % n if n < 0x100 else "\\u%04x" % n


class Printable:
    """Bytes in, printable text out; keeps a split UTF-8 sequence or CRLF for the next call."""

    def __init__(self):
        self._decode = codecs.getincrementaldecoder("utf-8")("backslashreplace").decode
        self._cr = ""

    def feed(self, data, final=False):
        text = self._cr + self._decode(data, final)
        self._cr = ""
        if text.endswith("\r") and not final:
            text, self._cr = text[:-1], "\r"
        return _CONTROL.sub(_show, text)


def _pump(src, dst):
    p = Printable()
    while True:
        data = os.read(src, 65536)
        out = p.feed(data, final=not data).encode("utf-8")
        while out:
            out = out[os.write(dst, out) :]
        if not data:
            return


def split_raw(argv):
    """`--raw` before the tile, or right after it: (raw, argv without it)."""
    for i in (0, 1):
        if argv[i : i + 1] == ["--raw"]:
            return True, argv[:i] + argv[i + 1 :]
    return False, argv


def run_printable(fn, *args):
    """Run fn(*args) in a child whose stdout and stderr pass through Printable.

    Returns the child's exit code. A fork, so that the clients fn starts, which
    inherit its descriptors, are covered without knowing them one by one."""
    sys.stdout.flush()
    sys.stderr.flush()
    pipes = [os.pipe(), os.pipe()]
    pid = os.fork()
    if pid == 0:
        for (r, w), fd in zip(pipes, (1, 2)):
            os.close(r)
            os.dup2(w, fd)
            os.close(w)
        fn(*args)
        sys.exit(0)
    threads = []
    for (r, w), fd in zip(pipes, (1, 2)):
        os.close(w)
        threads.append(threading.Thread(target=_pump, args=(r, fd), daemon=True))
        threads[-1].start()
    code = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
    for t in threads:
        t.join(5)  # a client left running in the background may keep the pipe open
    return code if code >= 0 else 128 - code
