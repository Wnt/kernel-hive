# kolibrios on the retronet: web and messenger

KolibriOS r8930, an operating system written in assembly. NetSurf opens the museum's web, and "ICQ client for Kolibri"
talks to HiveBot. **No printing:** KolibriOS has no printer support.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.4`, **DHCP** reservation; the system asks for it at boot, so nothing is set in the guest |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_KOLIBRIOS_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:04`. The golden holds the real one |
| tap / bridge | `kolibriosrn0` on `vmbr-rn`, made by `streamhost/stations/kolibrios/rn-tapnet.sh up`, which the launcher runs on every start |
| guard chain | `KOLIBRIOSRN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP |
| NIC | e1000, the card QEMU gave this machine before |
| messenger | UIN `52004`, OSCAR, TCP 5190 |
| joined | 2026-12-29 |

## The CD

The system runs from its CD and keeps its settings in a RAM disk, so all changes are on the CD:
`/data/vms/streamhost/assets/kolibrios/kolibri-retronet.iso`, made by
[`make-cd.sh`](../../../scripts/build-guests/assets/kolibrios/retronet/make-cd.sh) from the CD `tiles/kolibrios.sh` fetches.
It holds the station's ICQ password, so it is never published. The original CD stays where it was.

## NetSurf 3.4: four faults

`netsurf-fix.py` mends the program itself, byte by byte, and checks that it has the known program in hand.

- **Home page.** It was KolibriOS' forum, which the retronet does not have: "BadURL". Now `http://search.retronet/`.
- **Character sets.** The program's `iconv` stopped at the first letter outside ASCII, so a Latin-1 page ended there. `iconv.c` replaces it.
- **A page stopped loading until the mouse moved.** A timer returned its time to wait with the wrong sign.
- **An answer of 400 or more ended the program.** The server's own error page is shown now.

Drawn in 0.2 to 1.2 s: the search page, `users.html`, `yahoo.com`, `apple.com`, and "Not in the Museum's Internet".
Not tried: sending a form by POST, and redirects.

## ICQ client for Kolibri 0.1.30

Written by LV in 2011 and removed from KolibriOS' tree in 2014, when the network calls it used went away. `ki-port.py` and
`netnew.inc` move it to the present calls and mend what stopped it: the sign-on packet was built in a buffer
it believed to be empty, half a received packet blocked every later sign-on, and the password was scrambled in place.

- The icon is at the bottom left of the desktop. The program signs on by itself. Click HiveBot, write, press Enter.
- **One client only.** A second start, from the icon or the menu, brings the running window to the front and ends. Two clients
  with one number threw each other off the server for ever.
- **After a restore.** KolibriOS does not tell a program that the other end has reset the connection: the receive call goes on
  answering "nothing yet". The client asks the server for its own user information every 15 s. No word in 10 s means
  the line is lost, and it signs on again.
- A password with a `9`, `q` or `z` fails: the program's scrambling can make a zero byte of them.

## Checkpoint

[`golden-bake.sh`](../../../streamhost/stations/kolibrios/golden-bake.sh) makes the golden in a clone directory, from a cold boot. It
picks 1280×1024 at the boot menu, opens ICQ, waits for HiveBot's greeting, minimises the window and saves.
A golden belongs to one CD and one MAC: a new CD needs a new golden. While the station runs, bake beside it with a tap and guard chain of the
clone's own (`RN_TAP_IF`, `RN_TAP_IN_CHAIN`, `RN_TAP_PEER_TABLE`, and `ifname=` in the clone's `qemu-setup.sh`) and with the station's link off
(`set_link rn0 off`): both have the one MAC and address.
