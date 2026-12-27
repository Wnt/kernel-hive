# ps2m80 on the retronet: web, messenger and printing, in text mode

OS/2 2.0 of 1992 on the PS/2 Model 80. Lynx opens the museum's web, MICQ talks ICQ, and everything the machine prints goes
to the museum's HP printer ([`hpm477`](../../guests/hpm477.md)) by LPR.

**Status, 27 December 2026: proven on the build machine against a test bridge, not yet landed on the museum's server.**
The rig used the byte stream. The tap was tried by itself, with the shipped binary: ping, and ping after each of three restores.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.214`, **static**, in `C:\TCPIP\BIN\SETUP.CMD` on the disk image |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_PS2M80_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:d6`. It goes into the emulated card at each start, so a change needs no new disk |
| tap / bridge | `ps2m80rn0` on `vmbr-rn`. The launcher makes it with `kh-emu-netns` in the network namespace `ps2m80-rn`, then `streamhost/stations/ps2m80/rn-tapnet.sh up` puts it on the bridge behind its guard, on every start |
| guard chain | `PS2M80RN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP, hooked into `INPUT` on guest IP and guest MAC |
| NIC | WD8013EP/A for the Micro Channel, NDIS driver `MACWD.OS2`: I/O 800, RAM C000, IRQ 3 |
| default route | none |
| name server | `10.99.0.2`, in `C:\TCPIP\ETC\RESOLV` |
| messenger | UIN `88000`, old ICQ protocol (version 5), UDP 4000 |
| joined | 2026-12-27 |

## The emulated Ethernet, and two traps

86Box's own network code runs threads, and the fork that makes a visitor's machine keeps none of them. The patch adds
`network/net_kh.c`, which a timer of the machine polls: `KH_NET=tap:NAME`, or `KH_NET=tcp:IPV4:PORT` for a rig, with the
card's address in `KH_NET_MAC`.

- **The card's interrupt.** 86Box 6.0 raises it as an edge. The Micro Channel's interrupts are levels: a frame that came while
  the driver was at work was lost, and the card was silent from then on. The patch uses the level calls for the Micro Channel cards.
- **The fork.** The process that boots OS/2 lives on after the fork. A byte stream has to be hung up before it, or the old
  end stays open and the visitor's copy never gets a line. A tap is the same in every copy; the frames that waited in it are thrown away.

## OS/2's side

IBM TCP/IP 2.04 with its LAN transport. In `CONFIG.SYS`, in this order: the NDIS drivers and `NETBIND`, `CNTRL.EXE`,
`LPRMON.EXE`, and at the end a `CALL` of `SETUP.CMD`. `CNTRL.EXE` needs a moment before `ifconfig lan0` works, so `SETUP.CMD` asks until it does.
Start programs with `RUN=`: `detach` in `SETUP.CMD` stops the boot at a question.

INETD is not started. From the bridge the machine answers ping, and TCP ports 1 to 1100, 2049, 3000, 4000, 5190, 6000 and 8080 are all closed.

## Web

Lynx 2.7.1 with the EMX runtime, icon `Web`, home page `http://search.retronet/`. Its dark blue on black could not be read, so
the terminal description shows underlined text in cyan. `p`, then *Print on the office printer*, prints the page.

## Messenger

MICQ 0.43, icon `ICQ`. The ready desktop is not signed in: the visitor's copy signs in when the icon is opened, so nothing
stale can come out of a restore. `msg HiveBot/hello` sends a message; the slash parts the name from the text. Two changes in `micq.exe`:

- The server's receipt repeats only the first half of a packet's number, and MICQ compares both. It never saw a receipt
  and sent every message six times. It now compares 16 bits (file offset 0x721d, `3933747b85db75` to `663933747aeb15`).
- Bright blue is bright cyan.

It needs `HOME=C:/MICQ`, which `MICQ.CMD` and `CONFIG.SYS` set. When the server has dropped the session, after a long sleep for
instance, MICQ finds out at the next packet and ends. `MICQ.CMD` keeps the window and signs on again at a key. That first message is lost.

## Printing

`LPRMON -b -n -s10.99.0.50 -plp lpt1` takes all that goes to LPT1 and sends it by LPR, so `Office Printer`, `PRINT`,
`COPY FILE LPT1` and Lynx all print. The port driver for LPD of the same package does not open its settings in OS/2 2.0 and is not used.

The PostScript driver of 1992 writes `waittimeout`, `jobtimeout`, `setjobtimeout` and `setpapertray`, which the printer does not
know: it would stop at the first. In the disk image the first three are comments and the paper tray is a `pop`, at the same length.

## Proven in the rig

With the kiosk build, each visitor a forked copy:

- The search page, a search, and a message to HiveBot with its answer, after two restores in a row, each of which cut a live session.
- A page from DeScribe as PostScript, and one from Lynx as text, each with its LPR control file from `10.99.0.214`.
- Asleep while 3000 broadcasts came in: it answered ping at once, four times of four, twice with a restore as well.
- Asleep while the server dropped the ICQ session: signed on again at a key, and HiveBot answered.
- `1.1.1.1` is "Network is unreachable", and only `10.99.0.0` is in the routing table.
