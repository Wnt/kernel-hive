# labctl exec on Mac OS X: macosx (10.3) and g5 (10.4)

**Prepared, not run.** Contract: [`EXEC-CHANNEL-SPEC.md`](EXEC-CHANNEL-SPEC.md), kind `sh_tcp`: one root
`/bin/sh` per call behind the station's token, on TCP 7788 of the guest's retronet address. The launcher
does not change. The first run is on a clone.

| Station | Address | Service |
|---|---|---|
| `macosx` | 10.99.0.45 | `/etc/xinetd.d/khexec`, `only_from` labhost |
| `g5` | 10.99.0.212 | `/Library/LaunchDaemons/kh-exec.plist`, inetd-compatible |

1. `EXEC_TOKEN_MACOSX` / `EXEC_TOKEN_G5` into the box-side `registry/local.env`.
2. Station fresh from its checkpoint, nobody using it. `scripts/build-guests/macosx-exec/make-cd.sh <id>`
   puts the files in its CD drive as the volume `KH`.
3. In Terminal, `unset HISTFILE`, then `sudo sh /Volumes/KH/khinst.sh` (the visitor account has no
   password). The listing at the end must show 7788 and nothing else new.
4. `sudo -k`, eject `KH` in the Finder, then `guest-cd.py eject --station <id>`. Close Terminal, and put the
   scene back as it was.
5. Registry: `exec_kind` `sh_tcp`, `exec_host` the address, `exec_port` 7788. `scripts/dev/exec-accept.sh <id>`.
6. `checkpoint-guard recapture <id>`, and the acceptance again after a reset.

To settle on the clone:

- `guest-cd.py status --station <id>`: that QEMU's default CD drive is there, and its name. If it is not
  `ide1-cd0`, give `--drive`.
- That `/var/run/xinetd.pid` exists on 10.3, and that launchd of 10.4.0 takes a port number as
  `SockServiceName`.
- `sudo` with an empty password.
