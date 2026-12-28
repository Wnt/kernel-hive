# proliant380 on the retronet: web, print, ICQ

**Status: prepared on the test bench, 27 December 2026; not on the box yet.** Internet Explorer, printing and ICQ are proven after a
restore, ICQ against a local server with the museum's own server software and bot. The golden is still to be made on the box.

Shared design: [`ICQ-STATION-win2000.md`](ICQ-STATION-win2000.md). This file has what a domain controller needs besides.

## Allocation

| | |
|---|---|
| Address | `10.99.0.210/24`, **static in the guest**, no default gateway. Reserved in the address plan all the same |
| MAC | real one `RN_PROLIANT380_MAC` in the box's `registry/local.env`, placeholder `02:00:00:00:00:d2` in the repo. It is in the golden |
| Link | tap `proliant380rn0` on `vmbr-rn`, guard chain `PROLIANT380RN-IN`, `rn-tapnet.sh up` before QEMU |
| Card | the same rtl8139 in the same slot as before; only the netdev changed |
| ICQ | UIN `38100`, password `RETRONET_ICQ_PROLIANT380_PASS` in `registry/local.env` |

## Its own DNS, and the museum's

Active Directory needs the server's own DNS, so the card's DNS server is `10.99.0.210`. `dcpromo` had made a root zone (`.`),
with which a Windows DNS server never asks anybody else. The root zone is deleted, `10.99.0.2` is the forwarder, and the server
is a *slave*: it never tries the internet's root servers. `aldermoor.local` is answered here, every other name by the gateway.

## What the neighbours can reach: nothing

It is an unpatched Windows 2000 with some twenty open ports, so an **IPsec policy, "Museum network"**, is assigned
(*Local Security Settings*, *IP Security Policies*):

| Filter list | Action |
|---|---|
| Museum gateway and printer: my address to and from `10.99.0.2` and `10.99.0.50`, mirrored | Permit |
| All IP Traffic | Block |

`NoDefaultExempt=1` under `Services\IPSEC` takes away the hole for Kerberos, which would let in anything sent from port 88.
A visitor is the administrator and can take the policy off until the next reset. That opens nothing: the station's port on the bridge
passes only `10.99.0.2` and `10.99.0.50`, in both directions (`rn-tapnet.sh`, table `rn_proliant380`). The policy is the second lock.

**Windows' own TCP/IP filter does not do.** It also stops what the server sends to its own address: the sign-in took minutes
and the directory console said "The server is not operational". IPsec leaves traffic to oneself alone.

Also off: NetBIOS over TCP/IP (no broadcasts, no browser elections), and the services Alerter, Computer Browser, License Logging,
Messenger, Distributed Transaction Coordinator, Removable Storage, Remote Registry, Task Scheduler, both Link Tracking services and Automatic
Updates; `C$` and `ADMIN$` are gone. DHCP Server, WINS and IIS were never installed, and Routing and Remote Access does not run.
**The TCP/IP NetBIOS Helper must stay on**: without it no share opens by name (error 1231), not even the server's own.

## Measured on the bench (QEMU 11.2, no KVM)

| From the guest | |
|---|---|
| `10.99.0.2`, `10.99.0.50` | reply |
| `1.1.1.1` | destination host unreachable, no default route |
| `search.retronet` by the server's own DNS | `10.99.0.2` |
| `netdiag` | DNS test and Kerberos test passed, tickets for `krbtgt` and `ldap/alddc01` |
| `dcdiag /q` | only the two stopped Link Tracking services and old log entries |
| `\\alddc01.aldermoor.local\Public` | opens |

| From another address, 10.99.0.238 (48 TCP ports, 10 UDP ports, ping; also from source port 88) | |
|---|---|
| policy assigned | no answer at all, only ARP |
| the same with the policy off | 53, 88, 135, 389, 445, 464, 593, 636, 3268, 3269 and more open |

Not measured here, since the bench has no such host: `10.99.0.1:22` and `:8443`, and a default route added by the visitor. Do both on the box.

## Browser and printer

Internet Explorer 5 starts at `http://search.retronet/`, without a proxy. The default printer is **HP Color LaserJet M477 (hpm477)**: Standard TCP/IP Port
`IP_10.99.0.50`, raw 9100, SNMP off, Windows' own driver *HP Color LaserJet PS*. A web page arrived at the bench's stand-in as PostScript of
165 KB, a Notepad page after a restore as 34 KB.

## ICQ

ICQ 2001b, UIN 38100, *Auto Save Password*, server `10.99.0.2:5190`, **Keep connection alive** on, started with Windows into the tray. Its first
start after a sign-in shows an "Important notice": tick *Don't show this message again*, or it stands in the way at every cold boot.

Measured on the bench: signed in 36 s after a cold boot, untouched. After `loadvm` in a new process, with the server restarted in between so that the old
session was gone, it signed in again by itself **21 s** after the start of QEMU, without a question, and HiveBot greeted 5 s later. The greeting opens as a
button on the taskbar; the console stays in front. No nudge is needed.

A paused guest whose session the server cuts meanwhile: 2 s after `cont` it was signed in again, and a message to HiveBot was sent and answered. If the
server is down while Windows starts, a "Can't establish connection" window stays on the screen: never capture a golden in that state.

The network card does not jam during a pause: after `stop`, 3000 broadcasts into the station's own port and `cont`, 4 of 4 pings came back; the same with
`loadvm` instead of `cont`.

Three restores in a row, each in a new process and with the old connection still open on the server: ICQ signed in again after 4, 6 and 6 s, every time from
the same source port.

## Recipe

`scripts/build-guests/assets/proliant380/retronet/`, on a CD together with `bin\` (`dnscmd`, `reg`, `nltest`, `dcdiag`, `netdiag` from
`SUPPORT\TOOLS\SUPPORT.CAB` of the Windows disc) and `ICQ2001B.EXE` ([`ICQ-STATION-winxp.md`](ICQ-STATION-winxp.md), The installer).
Text files need CRLF. `D:\RUN name` runs `name.CMD` and sends its report to COM1.

1. `RUN RNET`: address, DNS, services, Internet Explorer. Then `NoDefaultExempt` (`REG_DWORD` 1) and the policy above, by hand in `secpol.msc`.
2. `RUN PRINTER`. 3. `ICQ2001B.EXE`; *Existing User*, 38100, then *Preferences*, *Connections*, *Server* as above. 4. `D:\POWER.VBS 2` (restart), `RUN TEST`.
5. `RUN FINISH`: takes away the build files, which hold the administrator's password, and icons that lead nowhere. Eject the disc.

Never call a script on that disc `NET.CMD`: with the disc as the current directory, `net` then starts the script again.

## Still to do, on the box

1. Start the packed disk cold with the station's launcher (KVM) and wait for ICQ to sign in.
2. Open HiveBot's window from the taskbar and close it, minimise the contact list to the tray, **then** run `scene.py` on the QMP socket. In the other order a
   second click on *People* starts renaming it.
3. Look at the picture, capture the golden, restore it in a new process, see HiveBot online; then `onboarded: true` in the roster.
4. From the guest: `10.99.0.1:22` and `:8443`, another station and `1.1.1.1` closed, also with a default route added by hand.
