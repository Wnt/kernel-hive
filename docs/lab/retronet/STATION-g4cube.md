# g4cube on the retronet: web, ICQ and printing

Mac OS X 10.1 with Internet Explorer 5.1 on the museum's web, the messenger Fire 1.0.4 for ICQ, and the museum's HP
printer ([`hpm477`](../../guests/hpm477.md)) as the default printer.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md), [`GATEWAY.md`](GATEWAY.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.211`, **dhcp**, reserved by MAC in `RETRONET_DHCP_RESERVATIONS` |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_G4CUBE_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:d3`. **It lives in the golden's device vmstate, so changing it needs a cold re-bake** |
| tap / bridge | `g4cubern0` on `vmbr-rn`, created and guarded by `streamhost/stations/g4cube/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `G4CUBERN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP, hooked into `INPUT` on guest IP and guest MAC |
| ICQ | UIN `10100`, nickname `g4cube`, password in `registry/local.env` as `RETRONET_ICQ_G4CUBE_PASS` |
| NIC | `-device sungem`, the GMAC Ethernet of the machine. Apple's own driver takes it as `en0`; no driver is installed |
| default route | no router from DHCP. 10.1 then makes a link-local default (`default link#2`), so it asks for every address with ARP on the retronet and gets no answer |
| joined | 2026-12-27 |

A new card is not used until System Preferences, Network has been opened: *New Port Detected*, OK, *Apply Now*.

## Web

Internet Explorer 5.1 uses the seamless `:80` door. Home page `http://search.retronet/`, set in its Preferences,
Browser Display.

## Messenger

Fire 1.0.4 (GPL), the build for 10.1 from the project's own files on SourceForge; the build for 10.2 and later is a
different file. An ICQ account in Fire has no server setting: it looks up `login.icq.com`, and the retronet's DNS answers
with the gateway. Set: update check manual, reconnect after the server closes, no client-to-client connections.

## Sign-in after a restore

The golden holds Fire **closed** and a small login item that waits for the gateway:
`/Library/Application Support/Kernel Hive/Sign In.app` (`scripts/build-guests/tiles/g4cube-net/`). When the gateway
answers it opens Fire, which signs in by itself. If Fire later runs for about 45 s without a connection to port 5190,
it is closed and opened again. If the visitor quits Fire, it stays quit. The item does nothing without the file
`account-ready` beside it.

Measured on a private copy of the ICQ server, 2026-12-27: signed in and greeted by HiveBot about 15 s after a restore into
a new process, a message answered, and signed in again by itself after the connection was cut. The contact list is the
server-side one: HiveBot is in the group *Default Group*, which Fire shows collapsed. The bot's account must not
require authorization (`rn-tool.py user-open`), or it stays offline in Fire.

Two traps of 10.1 behind its shape:

- AppleScript has no `do shell script`, and a shell script cannot be the executable of an application. The executable is
  a 4 KB static Mach-O from `make-launcher.py` that only runs `/bin/sh` with the script.
- `Hide` in `loginwindow.plist` must be a boolean. `defaults write` with an old-style list makes it a string, and
  loginwindow then opens no login item at all (`NSCFString boolValue` in the console log).

## Adding a card brings the screen saver back

Settings kept per host carry the Ethernet address in the file name, `localhost` without a card. The screen saver's *Never*
was in `~/Library/Preferences/ByHost/com.apple.screensaver.localhost.plist`; `setup.sh` copies it to the name of the card.
Another MAC needs the copy again.

## A long pause killed the card (fixed by 0024)

Measured 2026-12-27 without the patch: with the machine paused, 20 broadcasts did no harm; after 3000 the guest received
nothing once it ran again, also after a `loadvm` in the same process. Only a new QEMU process helped, and Fire went on
showing *Online* meanwhile. With `streamhost/qemu-patches/0024` the same test passes on arm64 and amd64, with and without
the `loadvm`, and checkpoints of the older binary still restore. **The station needs a binary with 0024**
(`/opt/qemu-g4cube-24`, recipe `g4cube-24` of `scripts/provision/build-station-qemu.sh`). `xserve` runs `/opt/qemu-g4cube`,
which does not have it.

With a working card, a connection cut during a 20 s pause was noticed and signed in again 15 s after the resume. A message sent
right after the resume was shown in the window but never arrived.

## Capturing the golden

Cold boot, wait for the DHCP lease, then cut the link with QMP `set_link rn0 off`, so that the login item is still
waiting in the checkpoint. Find the pointer address again ([g4cube](../../guests/g4cube.md)), pointer at (512,384),
`savevm golden`. The link state is not in the checkpoint: a restored station has its link.

## Printing

Print Center, *LPR Printers using IP*, `10.99.0.50`, default queue, with the PPD that `macos753` uses
(`scripts/build-guests/tiles/macos753-print/hpm477.ppd`, copied to
`/Library/Printers/PPDs/Contents/Resources/en.lproj`). It is the only queue and the default one.

## Services

Only `127.0.0.1:1033` (NetInfo) listens in the guest. Measured with `netstat -an`, 2026-12-27.
