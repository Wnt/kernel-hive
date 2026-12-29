# labctl exec on Mac OS X 10.3: macosx

Contract: [`EXEC-CHANNEL-SPEC.md`](EXEC-CHANNEL-SPEC.md), kind `sh_tcp`: one root `/bin/sh` per call behind the
station's token, on TCP 7788 of the guest's retronet address, 10.99.0.45. xinetd starts it, from
`/etc/xinetd.d/khexec`, for labhost only (`only_from`). The launcher does not change. The service is on the disk,
so it also comes up after a cold boot. (`g5`, 10.4, has the same through launchd: [`g5.md`](../guests/g5.md).)

Install, on a clone fresh from its checkpoint:

1. `EXEC_TOKEN_MACOSX` into the box-side `registry/local.env`.
2. `QMP=<the clone's qmp.sock> ip netns exec <its namespace> scripts/build-guests/macosx-exec/enable-exec.sh 10.99.0.45`.
   It opens Terminal from the Dock, becomes root with `sudo` (the visitor account has no password), takes the
   files through port 7788 with `nc`, quits Terminal, and puts the pointer back.
3. Compare its `before.png` and `after.png`, save the checkpoint, and run the acceptance again after a restore.

Known from the first runs:

- xinetd does not run while every service is off. The script starts it with the line that the startup item
  `IPServices` has.
- `netstat` without a name server takes minutes in Terminal, and Terminal asks before it quits while a program
  runs. So the script ends with no listing of ports; the listing comes through the channel.
