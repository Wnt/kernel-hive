# ultra45 on the retronet: web, messenger and printing

Solaris 10 6/06 has everything it needs on Sun's own disc: Mozilla 1.7, Gaim 1.5.0 and the LP print service. Nothing was downloaded.

**Status, 27 December 2026: made and proven on a copy of the machine on a Mac, against the museum's real web and ICQ server through a tunnel. Not yet
installed on labhost.**

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md), [`GATEWAY.md`](GATEWAY.md). The machine: [`ultra45.md`](../../guests/ultra45.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.206`, **static**. No DHCP: a restore moves the clock, and a lease would run out |
| MAC | the real one box-local in `registry/local.env` as `RN_ULTRA45_MAC`; the repo has the placeholder `02:00:00:00:00:ce`. **It is in the checkpoint and in the IDPROM, so changing it needs a cold start and a new checkpoint** |
| tap / bridge | `ultra45rn0` on `vmbr-rn`, made and guarded by `streamhost/stations/ultra45/rn-tapnet.sh up` from the launcher at every start |
| guard chain | `ULTRA45RN-IN`, and the bridge table `rn_ultra45`: the port talks to `10.99.0.2` and `10.99.0.50` and to no other station, in either direction |
| ICQ | UIN `34500`, nickname `ultra45`, password in `registry/local.env` as `RETRONET_ICQ_ULTRA45_PASS` |
| NIC | `-net nic,model=sunhme`: the card on the motherboard, `hme0`. `-device sunhme` would add a second card and leave the first without a cable |

## In the guest

[`scripts/retronet/guest/ultra45-retronet.sh`](../../../scripts/retronet/guest/ultra45-retronet.sh) has all of it. It was put together afterwards from the
pieces that were run one by one, and **has not been run as one script yet**. The machine then needs a cold start,
because the firewall's module is put into the network stack when `hme0` comes up.

- **Address:** `/etc/hostname.hme0`, `/etc/inet/hosts` and `ipnodes`, `/etc/resolv.conf` with `10.99.0.2`, `files dns` in `nsswitch.conf`. No
  `/etc/defaultrouter`. Without that file Solaris starts `in.routed`, which could learn a default route from another machine, so routing is off with
  `routeadm`.
- **Firewall:** IP Filter, part of Solaris 10. Out: everything, with state. In: ping, and TCP segments with ACK set, which open nothing. That closes X11 (6000) and the ports that the GNOME
  programs open, without touching the desktop. Telnet, rsh and the RPC services are off as well.
- **Web:** a bookmark *Museum Web* in Mozilla's toolbar and a link on the start page lead to `http://search.retronet/`. The start page stays the
  home page. The bookmark folder *Java Desktop System* is gone: its links went to a Sun redirector that no web copy has.
- **Printing:** queue `hpm477`, the default, raw TCP 9100 as on [`solaris`](../../guests/solaris.md). `/etc/lp/filter.table` did not exist, and `lp`
  refused every text file ("There is no filter to convert the file content") until the filters were registered with `lpfilter`. StarOffice 7 has its
  own printer list with an empty command: `Command=/usr/bin/lp -d hpm477` in `/usr/staroffice7/share/psprint/psprint.conf`.
- **Messenger:** `/.gaim/accounts.xml` with `prpl-oscar`, as on [`ubuntu`](STATION-ubuntu.md). HiveBot comes from the server-side list.

**Traps:**

- In Gaim 1.5's `prefs.xml` the preference `browsers/command` has type `string`. With `path` the reader puts everything after it one level too high,
  without a word: `autorecon.so` was not loaded, and a restored machine showed "34500 has been disconnected".
- **A restored machine uses the same source ports every time**, and the gateway still holds the session of the run before on them. It answers the SYN with
  a bare ACK and waits for a reset. IP Filter's `keep state` dropped that ACK, the guest never sent the reset, and Gaim stood at "Received authorization":
  the first restore signed in and the next did not. That is what the `flags A/A` rule is for. Test two restores in a row, not one.
- **A checkpoint taken away from the real gateway remembers that gateway's MAC** and sends to it until the entry runs out. Before `savevm`, take the
  port off the bridge, run `arp -d` for every neighbour in the guest's terminal and close it; `arp -an` then lists only the machine itself and `224.0.0.0`.
- Gaim signs off on SIGHUP and stays off. One started from a telnet session goes offline when that session ends.
- The old checkpoint's disk starts with the address of the user network, 10.0.2.15. The first `ifconfig hme0 10.99.0.206 netmask 255.255.255.0 up`
  has to be typed in the terminal.

## After a restore

Proven on a new emulator process, with the old connection cut on the gateway's side two and a half minutes before. A bench that forwards port 5190 with
`socat` keeps the old connection alive and makes a client without a reconnect look healthy; cut it first.

| What | Result |
|---|---|
| the gateway's reset of the old connection | 2 s after the start |
| Gaim signs in again, nothing clicked | 8 to 9 s later, no dialog on the screen. Three restores in a row, with the sessions of the one before still open: 9 to 15 s |
| after a pause during which the gateway closed the session | signed in again 9 s after the guest went on, and HiveBot answered |
| the network card after a pause with 3000 broadcasts | answers: 4 of 4 pings, twice after `cont` and twice after `loadvm` |
| HiveBot answers a message | yes, 9 s |
| Mozilla follows *Museum Web*, and prints | yes. The page printed was the museum's "not in the collection" answer for `www.nasa.gov`; `www.sun.com` of 1998 was opened before the checkpoint |
| pointer over `ptr.sock` | ten points, error 0 |
| idle, before the checkpoint | 3 to 5 % of a core on the Mac, with `prstat` running |

## Containment, measured in the guest

| From the guest | Result |
|---|---|
| `10.99.0.2`, `10.99.0.50` | answer |
| `1.1.1.1`, a home-network address | host unreachable |
| default routes | 0 |
| from `10.99.0.2` to the guest: 23, 111, 514, 515, 6000 and five of the high ports | closed |

The same holds on the bench after `route add default 10.99.0.1`. Still to measure on labhost, with and without that route: `10.99.0.1:22` and `:8443`, the box
on its own network, the router, `1.1.1.1`, and another station (`10.99.0.46`), which must not answer.

Telnet is closed, so a test that wants text back types `sh -i </dev/cua/a >/dev/cua/a 2>&1 &` in the guest's terminal and has a root shell on `serial.sock`.

## Open

- The restore on x86-64, and a page on the real `hpm477`. The bench had a stand-in that only stores the job.
- `onboarded` in `roster.json` is false until a frame from the station shows HiveBot.
