# What labhost accepts from its own interfaces

labhost runs the museum's guests and also belongs to the home LAN and to other
projects. This page is the whole of its packet filter, its ssh login rule and its
IPv6 setting. The rules match interfaces by **name**, and every tool reads its
rules back from the kernel before it says they are in place.

| Part | Covers | Loaded by |
|---|---|---|
| `retronet-fw` | `vmbr-rn` and the es40 links `tru64-g`, `w2kalpha-g` | the bridge's `post-up`; checked before every station start |
| `walkin-fw` | `vmbr-wi`, the cell bridges `wibr*` and their veth ends `wiv*` | the bridge's `post-up`; checked before every station start |
| `<station>/rn-tapnet.sh` | that station's own source address; no IPv6 on either end of an es40 link | the station's launcher |
| `host-fw`, layer `tunnel` | `wg0`: replies and the published UDP range only, nothing forwarded | `host-fw.service`, once confirmed |
| `host-fw`, layer `base` | everything else is dropped; `lo`, `vmbr0` and `vmbr-impair` stay open; nothing is forwarded | `host-fw.service`, once confirmed |

`streamhost@.service` runs `retronet-fw ensure` and `walkin-fw ensure` before a
guest starts. `ensure` checks, loads the rules again if they are missing, and
fails the start if they still are. A missing bridge is not a failure: nothing can
be attached to it.

## Changing `host-fw` without locking anybody out

The scripts arrive with `box-deploy`; that loads nothing. Each layer goes through
a trial that ends by itself.

```bash
ssh lab 'host-fw dry-run'            # counts and logs, drops nothing; leave it for a day
ssh lab 'host-fw report'             # the last rule of each chain = what would be dropped
ssh lab 'host-fw off base'           # end the dry run

ssh lab 'host-fw try tunnel 10'      # in force for 10 minutes, then removed by a timer
#   …open the public gallery from outside the LAN and check that a station plays
ssh -o ControlPath=none lab 'host-fw confirm tunnel'
ssh lab 'systemctl enable host-fw.service'      # confirmed layers at boot

ssh lab 'host-fw try base 10'
#   …checks below
ssh -o ControlPath=none lab 'host-fw confirm base'
```

`confirm` is refused from the connection that ran `try`: the new login is part of
the test. `host-fw off <layer>` removes a layer at once and for the next boot.

Checks during `try base`: a new ssh login, Proxmox on :8006, the gallery on the
LAN and from outside, `labctl exec` on a retronet station, and that the other
projects' guests answer (they are bridged and never meet these rules).

Another project that needs labhost on an interface of its own names it in
`/etc/default/host-fw`, not in the script:

```bash
OPEN_IFS="vmbr0 vmbr-impair podman0"   # may talk to labhost
FORWARD_IFS="podman0"                  # labhost may route for it
```

`scripts/host/host-fw-selftest.sh` builds the same interface names in network
namespaces and connects from every side; run it with `sudo` on CT950 after any
change to these scripts. The relay range is checked against `registry-v1.json` by
`make station-registry-check`.

## ssh: public keys only

`scripts/host/sshd-key-only.conf` is installed by hand, not by `box-deploy`. Keep
one session open throughout; a reload does not end sessions.

```bash
# 1. the way back first: in 10 minutes the file is gone again
ssh lab 'systemd-run --unit=sshd-undo --on-active=10min --timer-property=AccuracySec=1s \
  /bin/sh -c "rm -f /etc/ssh/sshd_config.d/10-key-only.conf; systemctl reload ssh"'
# 2. install, check the syntax, reload
ssh lab 'cat > /etc/ssh/sshd_config.d/10-key-only.conf && sshd -t && systemctl reload ssh' \
  < scripts/host/sshd-key-only.conf
# 3. a NEW login with a key, from every machine that logs in to labhost
ssh -o ControlPath=none -o BatchMode=yes lab 'echo key login works'
# 4. no password is offered any more: prints "Permission denied (publickey)"
ssh -o ControlPath=none -o PreferredAuthentications=none lab true
# 5. keep it
ssh -o ControlPath=none lab 'systemctl stop sshd-undo.timer'
```

A machine whose key is missing adds it from a login that works
(`/root/.ssh/authorized_keys`). The password still works at the console and in
Proxmox's web shell.

## IPv6

labhost has no IPv6 network. `/etc/sysctl.d/91-kernel-hive-ipv6.conf` turns
router advertisements off for `vmbr0` and for interfaces created later. It does
not turn IPv6 itself off, and it does not reach into containers.
