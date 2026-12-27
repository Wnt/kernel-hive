# g3aio on the retronet: web, printing and a messenger

Mac OS 8.1 on the Power Macintosh G3 All-in-One has everything it needs on its own disc: Netscape Navigator 3.01 opens
the museum's web, and LaserWriter 8 prints to the museum's HP printer ([`hpm477`](../../guests/hpm477.md)). AOL Instant
Messenger 4.2 is added, and signs in to the museum's ICQ server.

**Status, 27 December 2026: proven on the museum's server in a second copy beside the station; the station itself still
runs the disk and the program without a network.**

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.213`, **dhcp**, reserved by MAC in `RETRONET_DHCP_RESERVATIONS` |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_G3AIO_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:d5`. It goes into the emulated address EEPROM at each start, so a change needs no new disk |
| tap / bridge | `g3aiorn0` on `vmbr-rn`. The launcher makes it with `kh-emu-netns` in the network namespace `g3aio-rn`, then `streamhost/stations/g3aio/rn-tapnet.sh up` puts it on the bridge behind its guard, on every start |
| guard chain | `G3AIORN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP, hooked into `INPUT` on guest IP and guest MAC |
| peers | the nft table `bridge rn_g3aio` lets the port talk to the gateway `10.99.0.2` and the printer `10.99.0.50` only, plus ARP and the DHCP broadcast; no other station reaches this one, or is reached by it |
| NIC | the machine's own: BMAC in the Heathrow chip, Apple's driver `Ethernet (Built-In)` |
| default route | none (the lease carries no router; the TCP/IP control panel says `Router address: < not available >`) |
| joined | 2026-12-27 |

## The emulated Ethernet, and two traps

Our patch gives BMAC its DMA channels and interrupts. Two things cost time:

- The acknowledge register of the **second** interrupt bank has to drop the level of the two Ethernet DMA lines, as the
  first bank does for the others. Without it the first frame received stops the machine for good.
- The two bytes behind a received frame are its **length with the checksum**, big-endian; bit 15 means a bad frame. With
  zeros there the driver drops every frame and DHCP never gets past the offer.

## Web

Netscape sends a `Host:` header and uses the seamless `:80` door. The home page `http://search.retronet/` is set in
Options > General Preferences. The row of directory buttons is off, because they lead to Apple pages that are not here.
Mac OS loads TCP/IP only when a program asks for it, so the ready desktop has no address and no connection yet: each
restored copy does its own DHCP when the messenger or Netscape is opened, and nothing stale can come out of a restore.

## Printing

The icon `Museum Printer` on the desktop is an LPR printer for `10.99.0.50` with an empty queue name, made with Desktop
Printer Utility (Apple Extras > Apple LaserWriter Software). Its PPD is
`scripts/build-guests/tiles/macos753-print/hpm477.ppd`, in System Folder > Extensions > Printer Descriptions as
`HP Color LaserJet`. It is the only and so the default printer. AppleTalk stays off.

## Done on the disk, by hand

1. Extensions Manager: `OpenTptAppleTalkLib` on, restart. Without it the TCP/IP control panel does not open.
2. TCP/IP control panel: make TCP/IP active, Ethernet, Using DHCP Server, save.
3. Netscape: home page, Show Directory Buttons off. Its alias copied to the desktop.
4. The PPD and the desktop printer.
5. AIM: Easy Install, the account, and the settings below. `Launch AIM` removed from Startup Items, `Messenger Start` put there.
6. AIM quit, then Special > Shut Down.

## Proven in the rig

The search page and the directory, a printed page as PostScript with its LPR control file, both again after a restore.
`http://1.1.1.1/` fails at once and no frame for it leaves the machine. From the bridge the guest answers ping, and none
of the ports 21, 23, 80, 139, 427, 515, 548, 5190 and 9100 is open.

## Proven on the museum's server

27 December 2026, this branch's launcher and `rn-tapnet.sh`, one core at low priority, server load 6 to 18:

- Cold start to the ready desktop 62 s. The messenger was signed in about half a minute after that, and 36 s after a restore.
- A DHCP lease through the filtered port, in the first copy and in the restored one, the search page, one page on
  the HP printer, and an answer from HiveBot before and after the restore.
- With the messenger open and nobody at the machine: 30 % of a core, 167 MB. Without a network it was 28 %.
- Isolation, with frames sent from the station's own namespace as if the guest had a default route by `10.99.0.1` (Mac OS
  has no shell to try it from): the gateway's 80 and 5190 and the printer's 515 answer; labhost's 22 and 8443 on both its
  addresses, the router, the internet and `indyr4400` do not. ARP is let through, so the guest can see that others exist.

The test stopped itself near its end, at a load over 16. The machine did not end on SIGTERM: systemd killed it 90 seconds
later, and until then a new copy came up and took a third lease. The launcher sends SIGKILL itself after SIGTERM.

Not tried there: a sleep, and a visitor's session through the daemon.

## Messenger

ICQ 3.4 for the Mac needs Mac OS 8.6, so this machine has **AOL Instant Messenger 4.2.1147** (2000). It signs in at the
gateway's OSCAR door with the UIN `81000` as its screen name, as iChat does on `macosx`. The server needs no setting:
the retronet's name server answers `login.oscar.aol.com`. HiveBot comes from the server's list and shows as `10000`.

Settings: password saved, *Sign on at Launch* on; *Launch AIM when I start my computer*, the utility menu, mail alerts,
the stock ticker and the news ticker off. The buddy list stands at the left edge, clear of the icons.

**Signing in after a restore and after a sleep.** The ready desktop must not be signed in, since a restored connection
would be dead. The applet `Messenger Start` in Startup Items (stay open, no startup screen) gives the front to the
Finder, counts to its third idle event, eight seconds on, and opens the desktop alias `AOL Instant Messenger`. The ready
desktop is taken while it counts, so each copy opens AIM itself, and the first process never does.

Then it watches the clock. A station that nobody looks at is stopped, and the server drops its session after about 16
minutes. When the clock has gone more than ten minutes ahead between two looks, the applet signs AIM off and on again
through AIM's own AppleScript commands, with two more tries 20 seconds apart. A visitor who signs off or quits is left alone.

```applescript
global n, t, w
on run
  set n to 0
  set w to 0
  set t to current date
  tell application "Finder" to activate
end run
on idle
  set n to n + 1
  set d to (current date) - t
  set t to current date
  if n is 3 then tell application "Finder" to open file "AOL Instant Messenger" of desktop
  if n > 3 and d > 600 then set w to 1
  if w > 0 then again()
  return 4
end idle
on again()
  set k to w
  set w to w + 1
  if w > 12 then set w to 0
  try
    tell application "Finder" to set p to name of every process
    if p does not contain "AOL Instant Messenger (SM)" then
      set w to 0
    else
      with timeout of 20 seconds
        tell application "AOL Instant Messenger (SM)"
          if k is 1 then
            SignOff
          else if OnlineStatus then
            if k > 2 then set w to 0
          else if k is 2 or k is 7 or k is 12 then
            SignOn
          end if
        end tell
      end timeout
    end if
  on error
  end try
end again
```

AppleScript here is older than `try` without `on error`; Script Editor asks once where AIM is.

- **DPPC_BOOST_MS and the applet belong together.** A ready point much later than now would put AIM in the first process.
- **The second connection takes seven seconds more after a restore.** Every copy uses the same local ports, and the server
  still holds the last copy's session on port 2049. It answers the new one with an ACK, the guest resets it, and the next
  try gets through. The buddy list is there about half a minute after the restore.
- **Without the retronet** AIM says "Cannot locate the AOL Instant Messenger (SM) service" and stays at its sign-on window.
- **Sending works**, on a fresh connection and in a restored copy: HiveBot answers in eight seconds.
- **After the station has slept** it signs in by itself, 35 and 37 seconds after it is continued, and sending works again
  (two sleeps of eleven minutes in the rig, the server's end cut each time; in the second, 3000 broadcasts were sent to the
  stopped machine, and its Ethernet went on). A message sent before that is not delivered, but stays in the window. After a
  connection lost in a shorter pause AIM says "Your TCP/IP connection terminated" and waits for *OK* and *Sign On*.
- **Once, in the first copy after a cold start, AIM stayed at "Checking screen name & password".** The server had closed the
  first connection and the second was never opened. The cause is not known. Since then the Ethernet hands over frames that
  arrive within two milliseconds together; with that, 13 restores in a row and one cold start signed in. *Cancel* and
  *Sign On*, or a restore, are the ways out.
