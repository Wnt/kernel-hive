# xserve2008 on the retronet: web, iChat and printing

The Intel Xserve does what the G4 does, in the same way: [`STATION-xserve.md`](STATION-xserve.md) has the reasons, the list of what may pass and
the traps with names and the applet. This page has what differs. The station: [`../../guests/xserve2008.md`](../../guests/xserve2008.md).

## Allocation

| | |
|---|---|
| address | `10.99.0.8/24`, **static**, a second address on `en0`. No default route |
| own address | `192.168.10.2`, `server.riverside.private`, as on the G4: neither machine sees the other's |
| MAC | real value box-local in `registry/local.env` as `RN_XSERVE2008_MAC`; the repo has the placeholder `02:00:00:00:00:08`. **It is in the checkpoint** |
| tap / bridge | `xserve2008rn0` on `vmbr-rn`, made and guarded by `streamhost/stations/xserve2008/rn-tapnet.sh up` from the launcher on every start |
| guard | chain `XSERVE2008RN-IN`; bridge tables of the tap script and `rn_xserve2008_allow` |
| ICQ | UIN `16200`, nickname `xserve2008`, password in `registry/local.env` as `RETRONET_ICQ_XSERVE2008_PASS` |
| NIC | `-device rtl8139,bus=pcie.0,addr=0x19`; Apple's driver with one byte changed (`drivers.sh`) takes it as `en0` |

The launcher does not start the machine if the table `rn_xserve2008_allow` is not in force. The guest's own filter is the second lock:
`tiles/xserve2008-net/filter.sh` installs the rules of `tiles/xserve-net/` with this machine's address. `filter.sh build` leaves ssh open to the bench;
`lock.sh` closes it.

## The checkpoint

Start with the card on an empty hub (`-netdev hubport,id=rn0,hubid=0`), sign in, then:

1. Safari and Terminal: open, close their windows.
2. Server Admin. Wait for the green lights.
3. Workgroup Manager as `operator`. Move its window 35 pixels down, so that Server Admin's picture of the machine is in view.
4. iChat. After 75 s OK its alert; *Window > AIM Buddy List*.
5. Click Workgroup Manager's title, park the arrow at (1560,640), wait half a minute, `savevm golden`.

## Measured on labhost (2026-12-29)

A test machine on the real tap with the launcher's table.

| | |
|---|---|
| Restore, new process | 1.5 s; signed in to iChat with HiveBot listed within 40 s |
| Port 626 at the tap | nothing during a cold start, and nothing during a restore |
| From the guest | gateway answers ping; `search.retronet` in 0.02 s; printer port 515 open; labhost's 22 and the internet shut |
| From labhost | no ping, no web page |
| Safari, printing | a page from Safari was on hpm477 within a minute |
| HiveBot | window in 3 s, answer within 20 s |
