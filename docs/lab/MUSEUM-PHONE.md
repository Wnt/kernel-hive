# The museum's telephone exchange

Fax calls between stations, and between stations and the office printer (`hpm477`),
inside the box. Every line below was proven in both directions on a clone first.

| piece | where |
|---|---|
| exchange | `scripts/phone/exchange.py`, unit `kh-phone.service`, runs from `/data/kernel-hive` |
| the sockets' opener | `scripts/phone/door.py`: the only part with rights (see below) |
| the fax modem a guest finds | `scripts/phone/modem.py` |
| lines and numbers | `scripts/phone/exchange.json` |
| the printer's line | `scripts/phone/unitline.py` |
| a long page on its way | `scripts/phone/paging.py` |
| the printer's fax memory | `scripts/phone/memory.py`; `farend.py`, the exchange's own fax end; `ecm.py`, error correction |
| the printer's own faxes | `scripts/phone/outgoing.py` |
| a call between two stations | `scripts/phone/patch.py` |
| a line of sound | `scripts/phone/soundmodem.py`, `faxend.py`, `pump.py`, `bell.py` |
| a line of whole pages | `scripts/phone/pagemodem.py` |
| phone books for the guests | `scripts/phone/phonebook.py` |
| fax programs for UNIX and FreeDOS guests | `scripts/phone/kit/` |
| tests | `python3 scripts/phone/test_exchange.py`, `test_patch.py`, `test_ecm.py`, `test_memory.py`, `test_outgoing.py`, `test_pagemodem.py` (no guest needed); `test_soundmodem.py`, `test_pump.py` on labhost |
| sockets | `com1.sock`, `com2.sock` in the station's own directory, made by its QEMU |
| log | `journalctl -u kh-phone` (JSON lines: calls, AT commands, T.30 frames) |

## How a call goes

The printer's fax modem is a model inside its emulator (`hp-neptune-scorpio`, QOM
`/machine/faxspi`). Its phone line carries tones, V.21 frames and page data at exact
times, not sound. The exchange reads and drives that line through the printer's control
socket. On a station's side a station's QEMU has a serial port on a unix socket, the exchange
connects to it, and what the guest finds there is a Class 1 fax modem: `lib/faxmodem.py` of the emulator
project's package, unchanged. Fax programs therefore hold a real T.30 dialogue, and the
bytes of a page are the sender's own.

- **Nothing can leave the box.** The service has unix sockets only
  (`PrivateNetwork=yes`, `RestrictAddressFamilies=AF_UNIX`). A number that is not in
  `exchange.json` is not connected.
- **The modem code has no rights.** It runs as the user `kh-phone` without
  capabilities. `door.py` forks first and stays root: it opens the sockets that
  `exchange.json` names, following no symbolic link, hands them over connected, and
  touches the wake leases. It never reads what a guest wrote.
- **The last seven digits decide** which line is meant, so a program's area code or
  long-distance prefix does not matter.
- **The printer has a fax memory, and it is here.** Whoever calls the printer's number talks to
  `Taker` in `memory.py`, in the wall's time, and is told "received". `Giver` then calls the printer in the
  printer's time. The emulated printer's clock runs at 6 to 15 % of its speed while it draws, and a print job of
  six pages in colour is two minutes of that. A fax program asks "did you get it" three times and
  gives up after 20 s: Windows XP showed an error for a page that was printed (2026-12-28, repeated on clones).
  So the sender sees "sent" before the printer rings, and the paper comes about a minute later.
- **A fax that was taken is not lost.** It lies in `/var/lib/kh-phone/faxes` until the printer has confirmed it, so
  a restart of `kh-phone` only delays it. A printer that is away, busy or does not pick up is
  called again every 50 s for an hour; one that takes the call and breaks it off is called four times. Then the
  log says `FAX DROPPED`.
- **One caller at a time**, a second one gets `BUSY`; so does everybody while five faxes wait. The memory
  calls the printer while the next caller is on the phone.
- **Two stations talk directly.** `patch.py` turns one modem's line commands into the
  other one's line events, with the durations of a real wire, on the wall clock. The
  printer and its slow clock have no part in it, and several such calls can run at once.
- **A repeated question is held back.** A question repeated before its answer was due stays off
  the line, and its `OK` waits for the answer. FaxWorks once asked three times over the printer's.
- **A page goes out while the guest still gives it.** The modem once took the whole page
  before it sent a byte. A page of pictures is 200 KB, which NT 4.0 gives in 18 s, and the
  printer hangs up after 12 s of silence: the second page of a fax was lost (2026-12-28).
- **A slow guest's page is one carrier.** A Power Mac G5 gives its page more slowly than the line takes it, in
  short bursts. The carrier starts 1.2 s after `AT+FTM` at the latest, and zero bits fill the gaps, but only
  after a zero byte, where T.4 allows them. A block with error correction has no such place, so a page is recognised by a zero
  byte in its first 32 bytes, and anything else waits until it is complete.
- **A page to the printer has error correction, whatever the sender speaks.** The printer
  restarts itself when a page without it takes more than a minute, 70 KB at 9600 bit/s.
  The memory puts the mode into the sender's DCS (`ecm.py`), cuts the page into blocks of 25 s and asks the
  printer after each. Faxes between two stations are untouched.
- **A fax the printer sends stops here too, in both senses.** `Pickup` in `outgoing.py` answers in the name of
  the machine that was dialled and takes the pages with error correction: the printer repeats every block that
  did not come through. `Delivery` then calls the machine in the wall's time. Before (2026-12-29) the pages went straight
  through without error correction, a hundred bytes were missing now and then, `efax` rejected four faxes of eight, and the
  printer never repeats a rejected page. Now the exchange repeats it, three times in a call. Four calls are made, a
  busy or stopped machine is called every 50 s for a quarter of an hour, and then the log says `FAX DROPPED`.
  They wait in `/var/lib/kh-phone/outgoing`. The printer says "sent" before the machine rings; a page takes about two
  minutes in all instead of one and a half. A fax to the DataRover goes the same way and then over its line of sound.
- **Between two lines that keep faxes there is no call.** The printer's memory, its outgoing faxes, the DataRover
  and the Nokia each take a fax whole. When one of them has a fax for another, the pages change hands at once
  (`FarEnd.hand_to`, `handed-over` in the log). A call there took the page's whole time once more: 46 s of the three
  minutes from the printer to the DataRover (2026-12-29). `fax delivered` on such a line means that the other
  line has it; the machine has it when its own call ends.
- **XOFF is a pause, five seconds at most**, and never page data.
- **A machine that is too fast is stopped, in the way it asked for.** Without a word from it the exchange
  just stops reading its serial port. Microsoft At Work Fax (`win311`) asks for XON and XOFF with `AT\Q1` and `AT&K4`,
  takes a port that does not move for a dead modem, and breaks the page off after two seconds: from 28 to
  29 December 2026 it could not send. It now gets the XOFF it asked for.
- **A page nobody finishes ends after five seconds without data**, with `ERROR`, as T.31 says. A machine that is put back
  to its start in the middle of a page leaves its modem waiting for the rest, and nothing closes the serial
  port: the machine had no modem until its station was restarted. A modem whose far end has hung up goes on
  the hook by itself after ten seconds.
- **The phone wakes a paused station, and nothing disturbs a call.** While a call is up, and
  90 s after, the exchange holds the wake lease of the machines in it, the printer's too. So none
  is put to sleep or back to its start state, and a fleet rollout leaves it for later. After an
  hour a call holds nobody. A restart of `kh-phone` itself does cut a call: look for a fresh
  lease first, `find /run/streamhost/wake -name '*.lease' -mmin -2`. A fax that waits in the memory
  holds the printer awake too.
- **A guest that sleeps too deeply is kept awake.** Windows for Workgroups 3.11 reads its
  serial port only when something else wakes it, and its fax program then misses the
  answers of its own modem. Its line has `wake` in `exchange.json`: a second socket on the
  pointer agent's port (a QEMU `hub`), where the exchange writes a line feed every 20 ms
  during a call and 30 s after the last modem command. The agent takes an empty line as
  "stay awake" and gives Windows no idle time for two seconds.
- **A machine that waits for calls needs its modem as it left it.** The nine UNIX machines'
  checkpoints were saved with `efax` waiting, after its modem commands. `left_as` in
  `exchange.json` is that modem's state, given to the line when the exchange itself starts;
  without it the machine is deaf until something sends the commands again.
- **`patient`** holds the `OK` after "was that page all right?" until the answer comes, 12 s at
  most: `efax` gives up sooner than the printer has drawn its page.
- **`late_connect`** says `CONNECT` only when the other end has spoken: WinFax PRO on NT 4.0
  takes an earlier one for silence.
- **After a boot** the exchange starts by itself and makes `/run/streamhost` if no station
  has yet (`RuntimeDirectory=`; without it the start fails with 226/NAMESPACE).
- **A modem command does not stop the ringing.** FaxWorks sometimes sets its modem up again
  (`ATH0`, `ATZ`) at the first ring after a long pause, and answers the next one.
- **A station restart is not a modem reset.** The modem keeps the guest's settings when
  the serial socket closes, because a guest restored from its checkpoint believes the
  settings it made are still in force.

## A line of sound

The DataRover 840 has no modem to give commands to: its processor makes and hears the
telephone's sounds itself. Its line has `"kind": "sound"` in `exchange.json`, and what comes
through its `socket` is 16-bit big-endian samples, 7200 a second in both directions, while it
is off the hook. No samples for 2 s is on the hook. The bell is a switch on the emulator's
control socket (`bell`: path, port, field).

- **The exchange takes such a fax whole and then passes it on.** A fax machine gives up on an
  answer after three seconds of its own time. The emulator runs at 70 to 100 % of real time during
  a call, and a frame that is heard to its end before it is sent on adds more than two
  seconds. Passed straight through, one call in three worked. So `soundmodem.py` has a fax
  end on each side (`faxend.py`): the near one counts time in the machine's samples, the
  far one is an ordinary modem to `exchange.py`. The caller sees "sent" before the
  DataRover rings, and the DataRover sees "sent" before the other machine rings. In a
  guide, say it so: "the exchange keeps the fax and passes it on".
- **How long it is kept.** A fax that is not taken is offered four times, 20 s apart. A busy
  line is tried for a quarter of an hour, 50 s apart. Then the log says `FAX DROPPED`. Up to five
  faxes wait for the DataRover, then its line is busy. The pages are only in the exchange's memory,
  so **a restart of kh-phone loses them**. A reset of the station does not: a fax for an
  earlier visitor can ring the next one for a few minutes.
- A page that did not arrive is not confirmed: the answer is RTN, and the caller sends it again
  or tells its user.
- **A fault stays on its line.** An exception in the sound ends that call (`FAULT` in the log),
  closes the socket and plugs it in again. A sound line that cannot start at all, for want of
  numpy or libspandsp, is left out (`no-sound-line`).
- **A fast page can be too fast.** The DataRover asks for 20 ms a line (DIS bits 21 to 23).
  `stretched()` fills short lines up; without it the machine loses its place.
- `pump.py` turns bits into sound and back with **libspandsp** (`libspandsp2t64` on labhost,
  through ctypes) and needs numpy. Only a sound line loads them.
- **A gap in the sound costs the page.** The emulator waits up to a second for each word of the
  exchange (`mame-datarover-phone-wait.patch`). With the driver's own 50 ms the modem heard silence
  whenever the server was busy, and the calls broke at a different point each time.
- **Its connection outlives a restart of `kh-phone`.** The emulator accepts one only when the machine uses
  its telephone, and two can wait: after two restarts nobody phoned between, a third connection was
  refused and nobody could fax the machine (2026-12-29). `door.py` therefore leaves the connection with
  systemd (`FileDescriptorStoreMax=` in the unit). `systemctl stop` gives it up, `restart` does not. If the log has
  no `serial-open` for `datarover` after a start, restart that station while `kh-viewers` says `free`.
- Two sounds never overlap: a signal waits for the one before it, and 75 ms.

```json
{"name": "datarover", "station": "datarover", "number": "408 555 0184",
 "kind": "sound", "socket": "/data/vms/streamhost/stations/datarover/phone.sock",
 "bell": {"path": "/data/vms/streamhost/stations/datarover/ctl.sock",
          "port": ":PHONE_RING", "field": "Incoming telephone ring"}}
```

## A line of whole pages

The Nokia 9300 is a telephone, and its fax modem is a chip that its own fax program speaks to
through the telephony server. EKA2L1 has a model of that server's fax calls
(`services/etel/fax.cpp` in the fork), and the model hands the exchange finished pages: scan
lines in T.4 code, over the unix socket that `EKA2L1_FAX_SOCKET` names. `pagemodem.py` has the
few words of that socket in its head comment. From there it is `farend.py`'s work: the
exchange takes the fax whole, the phone says "sent", and then the call is made, with the same
retries and the same `FAX DROPPED`.

- **The phone only calls out.** Its line has no number, so nobody can dial it; 555-0193
  stays in `reserved` and is the sender's name on the page (`defaults.sender`).
- **A call to a number that is not there ends at once** with `NO CARRIER`, and with no exchange
  at the socket the phone says that there is no dial tone.

## Lines

| number | who | program |
|---|---|---|
| (408) 555-0150 | `hpm477` | the printer's own fax |
| (408) 555-0197 | `magiccap`, COM2 | Microsoft Fax in the Windows 98 under Magic Cap |
| none | `magiccap`, COM1 | Magic Cap's own fax, which only calls out |
| (408) 555-0131 | `win311`, COM2 | Microsoft At Work Fax, in Mail |
| (408) 555-0195 | `win95` | Microsoft Fax, in the Inbox |
| (408) 555-0198 | `win98se` | Microsoft Fax from the Windows 98 CD (`tools/oldwin95/message`) |
| (408) 555-0120 | `win2000` | the Fax Service |
| (408) 555-0101 | `winxp` | Fax Services and the Fax Console |
| (408) 555-0140 | `os2warp`, COM2 | FaxWorks for OS/2 2.00.01 (IBM Developer Connection 8) |
| (408) 555-0112 | `ubuntu` | efax-gtk |
| (408) 555-0122 | `debian22` | efax-gtk |
| (408) 555-0162 | `redhat62` | efax-gtk |
| (408) 555-0164 | `suse64` | efax-gtk |
| (408) 555-0141 | `freebsd411` | efax-gtk, a Linux program there |
| (408) 555-0108 | `pcbsd` | efax-gtk, a Linux program there |
| (408) 555-0114 | `netbsd14` | efax-gtk, a Linux program there; its `efax` is NetBSD's own |
| (408) 555-0115 | `slackware`, COM2 | efax, with `fax-ask` in a terminal window |
| (408) 555-0130 | `openbsd` | efax, with `fax-ask` in a terminal window |
| (408) 555-0196 | `nt4` | WinFax PRO 10 |
| (408) 555-0105 | `g5` | Mac OS X's own fax: Fax PDF in every Print window |
| (408) 555-0106 | `freedos` | BGFAX 1.70, in the menu under F |
| (408) 555-0184 | `datarover` | Magic Cap's own fax, over a line of sound |
| none | `nokia9300` | the phone's own fax, which only calls out: Documents, Send, Via fax |

FreeDOS answers only while a visitor has chosen to wait for a fax, so it is in no phone book
(it has no `title`).

Every other machine that could have a fax program has its number already, under
`reserved` in `exchange.json`; a caller gets no answer there.
`planned` names those whose station does not exist yet. A phone book holds only machines that answer, so a reserved number is in none.

Magic Cap 1.0 has no fax reception (its program holds `AT+FTH`, `+FRH` and `+FTM`, and
no `+FRM`), so a fax to that machine is answered by Windows.

Magic Cap dials in two commands, `ATDT 555-0150;` and then a bare `ATD`: the `;` ends a
part of the number. `museum_modem()` adds that. It also says "another page follows" after
every card and hangs up; a card is one page whatever its length (95 lines tried), so its
line has `one_page` and the exchange passes on "that was the last page". Without it Windows
2000 and FaxWorks throw the card away and the printer says "Communication error".

## Adding a line

1. Give the station's launcher a serial port:
   `-chardev socket,id=com1,path=$B/com1.sock,server=on,wait=off -serial chardev:com1`.
   QEMU must be the listening end: with `reconnect-ms` QEMU 11.0.2 aborts, guest and
   all, when the exchange restarts (reproduced with an empty machine, 2026-12-24).
   A port that was not there before changes the device set: recapture the checkpoint.
2. Move the line from `reserved` to `modems` in `exchange.json` and restart `kh-phone`. A
   line with a `title` is in the phone book.
3. Put the other machines in the guest's own address book, so that a visitor picks a name
   and never needs a number. `phonebook.py --station <id> DIR` writes the file for FaxWorks
   (`FAX.PBK`, its own format) and for the Windows Address Book (`MUSEUM.CSV`: File,
   Import, Other Address Book), and `EFAXGTK`, which is `~/.efax-gtk_addressbook`. Microsoft Fax on 95 and 98 has no import: type the entries
   once (Address Book, New Entry, Fax) and copy the `.pab` file to the other one. Mail in
   3.11 has none either: Mail, Address Book, New, Microsoft At Work Fax.
   The printer needs nothing: after every start its launcher marks the fax as set up, so its
   Fax button opens the number pad and not HP's wizard, and writes the book through the
   printer's web page (`phonebook.py --printer`, unit `kh-hpm477-phonebook`). Neither its
   seed nor its checkpoint knows of either.
   A line that answers without a modem of its own (`kind: sound`) must send the 2100 Hz answer
   tone: the printer hears nothing before it, computers do not mind.
4. Leave the fax program running in the checkpoint. Microsoft Fax answers only while the
   Inbox is open (Mail in 3.11, minimised is enough), FaxWorks only while its window exists (minimised is enough) and after
   Fax, Receive, All calls. The Windows 2000 and XP services need no window.
   The UNIX machines need no window: see below.
5. Turn the guest's own power saving off: Windows 98 switches its monitor off after 15
   minutes, and a call then finds a black screen.
6. On a familiar system say in the exhibit note how to fax; on others write the paper guide, `spa/src/museum/manuals/<id>.json`, with a page about the fax
   (`"line": true`): a test checks the names and numbers on it against `exchange.json`. In FreeDOS the names are in
   `kit/freedos/FAX.BAT`.
7. Send the first fax after a reset *to* the station. A checkpoint can look right and still
   fail that one.

## The UNIX machines

`kit/install-kit <station> "<title>" <number>`, as root in a directory with the kit's files,
puts the scripts in `/usr/local/bin` and `conf.<station>` in `/etc/museumfax`;
`kit/fax-menu <station>` then puts Fax in the desktop's menu and starts the answerer with the session.

- `fax-answer` waits with `efax`, keeps what comes in `~/faxin` and opens it with `fax-view`.
  **Never empty `~/faxin` while it runs.** `efax` has already chosen a directory in it for the
  next fax; without that directory it answers and hangs up. Saved in a checkpoint, that is the
  first fax after every reset (six machines, 2026-12-24). To clean up, end the waiting `efax`:
  the loop makes a new directory. Then delete the older ones.
- `fax` opens efax-gtk with a greeting ready. `fax-ask` asks for a name and a letter in a
  terminal, on every one of them; on Slackware and OpenBSD it is all there is.
- The printer called Fax (`fax-spool`, `fax-desk`) opens what is printed on it in efax-gtk.
- **KDE 3 (FreeBSD, PC-BSD) has a fax program of its own**, KdeprintFax: the printer "Send to
  Fax" in every KDE print dialog. It reads KDE's address book, `~/.kde/share/apps/kabc/std.vcf`,
  which `fax-menu` fills from efax-gtk's book. It sends by running efax's script by name, `fax
  … send <number> <file>`, and here that is the kit's `fax`: given `send` it calls at once and
  opens no window (until 28 December 2026 it opened efax-gtk, and the number had to be chosen
  twice). KdeprintFax shows its exit code and its output (Fax, View Log). KDE 1 and GNOME
  have no such program.
- efax-gtk 2 needs GTK 2, which only Ubuntu has. The others get efax-gtk 1.0.1a from Debian
  3.0 with its own libraries in `/usr/local/museumfax`, started through its own `ld-linux.so.2`.
  FreeBSD, PC-BSD and NetBSD run the same files with their Linux emulation.
- The binaries are not in git. `kit.tgz` (that tree), `bin.openbsd.tgz`, `efax-src.tgz`, `efax-gtkrc`, BGFAX
  1.70 and the WinFax PRO 10 CD are in the media archive as `museum-fax/…`.

A new checkpoint for one of these machines is made in a clone and its disk swapped in.
**The clone must be saved with the station's own kinds of network.** A `user` network has a
state of its own in the checkpoint: with one more of them than the launcher has, the station
does not start (`Unknown section or instance 'slirp' 1`). Put a hub between the card and the
clone's extra network, and `netdev_del` that network before `savevm`; the card's link stays up.
Load the result once with the launcher's own number of `user` networks before the swap.
PC-BSD's Kopete signs out as soon as it cannot reach the museum's network: send it the signal
STOP before the work, and save while a job in the guest waits 25 s to send it CONT.

## Walk-in copies have no line

A visitor who is not signed in uses a copy of a machine, and a copy is kept apart
from everything else. Its modem socket is in its own folder, where nobody
answers, and its disk is an older one without the fax programs. The 3D hall
therefore leaves out the pages about faxing (`"line": true` in a paper guide, checked by
`manuals.test.ts`) for those visitors, on the machines they cannot use as well
(`Manuals.line`, set by `MuseumView.tsx`). A signed-in user sees them.

The copies are read from the station's own launcher, so a modem added to a
station named in `registry/walkin/` changes them too, and can stop new ones from
being made without anything looking wrong while the old ones last. Run
`cd scripts && python3 -m unittest serve.walkin.test_landed_launchers
serve.walkin.test_walkin` after any such change.
