# unix-inetd — `labctl exec` for a guest that has inetd

`kh-exec.sh` is the whole guest side of `exec_kind: sh_tcp`. The host side is
[`scripts/labctl.d/shexec.py`](../../../scripts/labctl.d/shexec.py), the contract is
[`EXEC-CHANNEL-SPEC.md`](../../../docs/lab/EXEC-CHANNEL-SPEC.md).

1. Install the script root-owned and mode 0700, with `@TOKEN@` replaced.
2. `/etc/services`: `khexec 7788/tcp`
3. `/etc/inetd.conf`: `khexec stream tcp nowait root <path>/kh-exec kh-exec`
4. Send inetd a HUP. If inetd was not running, start it at boot with **only** this
   line: do not switch the guest's other services on.

A guest without inetd but with Python 2 runs `kh-listen.py` in its place (`ubuntu`).
Old Linux stations have an installer for the live machine:
[`enable_exec_linux.py`](../../../scripts/build-guests/common/enable_exec_linux.py).

Traps:

- inetd turns a service off for ten minutes when it starts too often (NetBSD and
  old Linux: 40 a minute). Write `nowait.400` where that inetd knows the syntax.
- A missing newline at the end of `inetd.conf` or `services` loses the last line.
- `xinetd` and `launchd` want their own form of the same thing; Solaris 10 wants
  `inetconv` after step 3.
- Solaris and AIX stations: [`enable-exec.py`](../../../scripts/build-guests/unix-exec/enable-exec.py)
  does all four steps on the running guest.
