# macos9 on the retronet — web, ICQ and printing

Mac OS 9.2.2 with Internet Explorer 5 on the museum's web, ICQ 3.4 for the Mac signed
in with HiveBot in its list, and the museum's HP printer
([`hpm477`](../../guests/hpm477.md)) as an icon on the desktop.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md),
[`GATEWAY.md`](GATEWAY.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.44`, **dhcp**, reserved by MAC in `RETRONET_DHCP_RESERVATIONS` |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_MACOS9_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:2c`. **It lives in the golden's device vmstate, so changing it needs a cold re-bake** |
| tap / bridge | `macos9rn0` on `vmbr-rn`, created and guarded by `streamhost/stations/macos9/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `MACOS9RN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP, hooked into `INPUT` on guest IP and guest MAC |
| ICQ | UIN `92200`, nickname `macos9`, password in `registry/local.env` as `RETRONET_ICQ_MACOS9_PASS` |
| NIC | `-device sungem`, the GMAC Ethernet a Power Mac G4 has. Apple's own driver takes it; no driver is installed |
| default route | none (the DHCP lease carries no router) |
| joined | 2026-12-23 |

TCP/IP is set to Ethernet built-in, using DHCP server.

## Web

Internet Explorer 5 uses the seamless `:80` door. Home page `http://search.retronet/`.
The bare address `http://10.99.0.2/` answers 404, which is an answer to a browser and
an error to `URL Access Scripting`: probe a name, not the address.

## Messenger

ICQ 3.4 for Mac OS (`icq34.sit`, [`ASSETS-MANIFEST.md`](../ASSETS-MANIFEST.md)), server
`10.99.0.2` port `5190`. The contact list comes from the
server (`seed_contacts.py ssi macos9 --apply`). Set *All users may add me*:
otherwise it publishes "My authorization is required".
Some of its dialogs do not take Return; click OK.

## Sign-in after a restore, and how to capture the golden

A messenger that is signed in when the golden is captured is a dead one after the
restore: its TCP connection is hours old and ICQ does not notice. So the golden holds ICQ **not running**,
and a small AppleScript applet that is waiting for the gateway. After a restore the
applet's next try succeeds and the messenger signs in within a minute.

The applet has to be waiting *during* the capture, so the guest must not reach the
gateway then. Block it on labhost for the time of the capture, and only this tap:

```sh
nft -f - <<'X'
table bridge capture_macos9 {
  chain f { type filter hook forward priority -200;
    iifname "macos9rn0" ip daddr 10.99.0.2 tcp dport { 80, 5190 } drop
  }
}
X
# cold boot, arrange the scene, pointer at exactly (512,384)
checkpoint-guard recapture macos9
nft delete table bridge capture_macos9
serve/reset-tile.sh macos9     # and look at the frame: signed in
```

The applet starts by itself at every cold boot (`System Folder:Startup Items:ICQ Sign In`, saved from Script Editor as a Classic Applet that never shows its startup screen). Its source:

```applescript
repeat
	try
		with timeout of 8 seconds
			tell application "URL Access Scripting" to download "http://search.retronet/" to file "Macintosh HD:System Folder:Preferences:hive probe" replacing yes
		end timeout
		exit repeat
	end try
	delay 1
end repeat
tell application "Finder" to open file "ICQ" of desktop
```

## ICQ over a long sleep

ICQ 3.4 does not come back from a lost connection by itself. It goes on showing
*Available*, the first message fails with *The send operation has time out*, and then
comes *Error Logging in*, with *Auto-reconnect to server* on or off. OK and then *Connect*
sign it in again, and so does a reset. An applet cannot do it: ICQ answers `close window`
and `quit` from AppleScript, but its modal loop goes on, and `status` and `connected` of
its scripting dictionary only return errors.

A paused station used to lose the connection after 2 to 16 minutes, when the server gave
it up. Two things keep it now:

* [`oscar_hold.py`](../../../scripts/retronet/oscarhold/oscar_hold.py) in the gateway
  answers the server for the sleeping machine ([`GATEWAY.md`](GATEWAY.md#the-relay-for-sleeping-stations));
* QEMU patch `0024`, without which the network card hears nothing after a long pause
  ([`qemu-patches`](../../../streamhost/qemu-patches/README.md)).

Both are live since 2026-12-27, each proved by itself. A message sent after a sleep of
more than 20 minutes with both in place is still to be tested.

## Printing

LaserWriter 8 sends over LPR to `10.99.0.50` with the PPD that `macos753` uses,
`scripts/build-guests/tiles/macos753-print/hpm477.ppd`. The desktop printer
*HP Color LaserJet* is the default. Proved with a SimpleText page.
