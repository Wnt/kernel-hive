# The museum's telephone exchange

Fax calls between stations and the office printer (`hpm477`), inside the box. Both
directions were proven on clones on 2026-12-24 (`magiccap`: see its guest doc).

| piece | where |
|---|---|
| exchange | `scripts/phone/exchange.py`, unit `kh-phone.service`, runs from `/data/kernel-hive` |
| lines and numbers | `scripts/phone/exchange.json` |
| tests | `python3 scripts/phone/test_exchange.py` (no guest needed) |
| sockets | `com1.sock`, `com2.sock` in the station's own directory, made by its QEMU |
| log | `journalctl -u kh-phone` (JSON lines: calls, AT commands, T.30 frames) |

## How a call goes

The printer's fax modem is a model inside its emulator (`hp-neptune-scorpio`, QOM
`/machine/faxspi`). Its phone line carries tones, V.21 frames and page data at exact
times, not sound. The exchange reads and drives that line through the printer's control
socket. On the other side a station's QEMU has a serial port on a unix socket, the exchange
connects to it, and what the guest finds there is a Class 1 fax modem: `lib/faxmodem.py` of the emulator
project's package, unchanged. The two fax programs therefore hold a real T.30 dialogue;
nothing converts or stores the page between them.

- **Nothing can leave the box.** The service has unix sockets only
  (`PrivateNetwork=yes`, `RestrictAddressFamilies=AF_UNIX`). A number that is not in
  `exchange.json` is not connected.
- **The last seven digits decide** which line is meant, so a program's area code or
  long-distance prefix does not matter.
- **One call at a time**: the printer has one line. A second caller gets `BUSY`.
- **The phone wakes a paused station.** While a call is up, and 90 s after, the exchange
  holds the station's wake lease.
- **A station restart is not a modem reset.** The modem keeps the guest's settings when
  the serial socket closes, because a guest restored from its checkpoint believes the
  settings it made are still in force.

## Lines

| number | who | program |
|---|---|---|
| (408) 555-0150 | `hpm477` | the printer's own fax |
| (408) 555-0197 | `magiccap`, COM2 | Microsoft Fax in the Windows 98 under Magic Cap |
| none | `magiccap`, COM1 | Magic Cap's own fax, which only calls out |

Magic Cap 1.0 has no fax reception (its program holds `AT+FTH`, `+FRH` and `+FTM`, and
no `+FRM`), so a fax to that machine is answered by Windows.

Magic Cap dials in two commands, `ATDT 555-0150;` and then a bare `ATD`: the `;` ends a
part of the number. `museum_modem()` adds that.

## Adding a line

1. Give the station's launcher a serial port:
   `-chardev socket,id=com1,path=$B/com1.sock,server=on,wait=off -serial chardev:com1`.
   QEMU must be the listening end: with `reconnect-ms` QEMU 11.0.2 aborts, guest and
   all, when the exchange restarts (reproduced with an empty machine, 2026-12-24).
   A port that was not there before changes the device set: recapture the checkpoint.
2. Add the line to `exchange.json` and restart `kh-phone`.
