# macosx on the retronet — web, ICQ network and printing

Mac OS X 10.3 has everything it needs on its own disc: Safari opens the museum's
web, iChat AV signs in to the ICQ gateway with HiveBot in its Buddy List, and every
Print dialog leads to the museum's HP printer ([`hpm477`](../../guests/hpm477.md)).

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md),
[`GATEWAY.md`](GATEWAY.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.45`, **dhcp**, reserved by MAC in `RETRONET_DHCP_RESERVATIONS` |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_MACOSX_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:2d`. **It lives in the golden's device vmstate, so changing it needs a cold re-bake** |
| tap / bridge | `macosxrn0` on `vmbr-rn`, created and guarded by `streamhost/stations/macosx/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `MACOSXRN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP, hooked into `INPUT` on guest IP and guest MAC |
| ICQ | UIN `10300`, nickname `macosx`, password in `registry/local.env` as `RETRONET_ICQ_MACOSX_PASS` |
| NIC | `-device sungem`, the GMAC Ethernet a Power Mac G4 has. Apple's own driver takes it; no driver is installed |
| default route | none (the DHCP lease carries no router) |
| joined | 2026-12-23 |

In the guest the card is **`en1`**; `en0` is FireWire. The kernel log repeats
`UniNEnet::stopPHY - timeout on SoftwareReset` about fifteen times at boot. It does
no harm.

## Web

Safari 1.0 (the one on the 10.3 disc) sends a `Host:` header and uses the seamless
`:80` door. The home page `http://search.retronet/` is set in Internet Config
(`WWWHomePage`), where Safari and Internet Explorer both read it. The Apple bookmark
opens the corpus's `www.apple.com` of May 1998, the iMac announcement.

## Messenger

iChat AV 2 knows only AIM accounts, and the gateway's OSCAR door takes a UIN as the
screen name. The server setting is `10.99.0.2` port `5190` in the account's Server
Settings. HiveBot comes from the server-side list and shows by name.
Only HiveBot is on that list: iChat shows every other station as a bare number, so the
full roster is not for this one. After a fleet-wide `seed_contacts.py ssi --apply` put
it back with `rn-tool.py ssi-seed 10300 10000=HiveBot` in CT 951.

## Sign-in after a restore, and how to capture the golden

A messenger that is signed in when the golden is captured is a dead one after the
restore: its TCP connection is hours old and iChat answers with the alert "Lost connection with AIM" and stays offline. So the golden holds iChat open and **offline**,
and a small AppleScript applet that is waiting for the gateway. After a restore the
applet's next try succeeds and the messenger signs in within ten seconds.

The applet has to be waiting *during* the capture, so the guest must not reach the
gateway then. Block it on labhost for the time of the capture, and only this tap:

```sh
nft -f - <<'X'
table bridge capture_macosx {
  chain f { type filter hook forward priority -200;
    iifname "macosxrn0" ip daddr 10.99.0.2 tcp dport { 80, 5190 } drop
  }
}
X
# cold boot, arrange the scene, pointer at (840,525)
checkpoint-guard recapture macosx
nft delete table bridge capture_macosx
serve/reset-tile.sh macosx     # and look at the frame: signed in
```

The applet starts by itself at every cold boot (the visitor's login item `/Library/Application Support/Kernel Hive/Sign In.app`, built with `osacompile`, `LSUIElement` so that it has no Dock icon). Its source:

```applescript
repeat 1200 times
	try
		do shell script "/usr/bin/curl -s -m 2 http://10.99.0.2/ >/dev/null"
		exit repeat
	on error
		delay 1
	end try
end repeat
tell application "iChat" to log in
```

With the gateway blocked, iChat started from the Dock settles at *Offline* without an
alert. Wait for the Buddy List and move the pointer.

## Printing

CUPS in 10.3 prints to `lpd://10.99.0.50/` with the printer's own PPD. The queue is
the default printer in every Print dialog. Proved with a text page from `lp` and with
the 1998 Apple page from Safari.

## Containment, measured from Terminal in the guest (2026-12-23)

| From the guest | Result |
|---|---|
| gateway `10.99.0.2:80`, printer `10.99.0.50:515` | open |
| labhost `10.99.0.1:22` and `:8443` | closed |
| labhost's home-network address, `:22` and `:443`; the home router `:80` | closed |
| `1.1.1.1:443` | closed |

The same after `sudo route add default 10.99.0.1`: `RETRONET-FWD` forwards nothing that
comes in on `vmbr-rn`.

## Capturing: the dirty command

Typing changes nothing when iChat's Buddy List is in front, so `checkpoint-guard` needs
a `CPG_DIRTY_CMD` that opens the Apple menu over QMP (move to (27,10), click, wait 2 s).

## Speed

This guest is limited by the CPU of its emulator. See patch `0015` in
[`streamhost/qemu-patches/README.md`](../../../streamhost/qemu-patches/README.md).
