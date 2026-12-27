# The museum's Cray X-MP

One emulated machine, two terminals in the hall, one printer. The stations
`craystation` and `crayconsole` are only glass; the machine is a service of its own.

| piece | where |
|---|---|
| the machine's keeper | `scripts/cray/cray-machine.py`, unit `kh-cray.service`, runs from `/data/kernel-hive` |
| simulator | `cray-sim` by Andras Tantos with `scripts/cray/cray-sim.patch`; COS 1.17 from the same repository |
| the museum's jobs | `scripts/cray/jobs/`: `JMANDEL` (own CAL program), `JAUDIT` (Cray's AUDIT) |
| builder | `scripts/build-guests/tiles/craystation.sh`: simulator, jobs, installation of COS, rootfs |
| assets | `/data/vms/streamhost/assets/crayxmp` |
| the terminals | `streamhost/stations/{craystation,crayconsole}/`: Xvfb, xterm, `cray-term.pl` in an nspawn container; the scripts are identical, `CRAY_CONSOLE` tells them apart |
| state and screens | `echo status \| socat - UNIX-CONNECT:/run/kh-cray/ctl.sock`; `journalctl -u kh-cray` |
| printouts | `/run/kh-cray/print/<time>-<dataset>.txt`, the last 40 |

## How it goes

- **Start.** The keeper copies the installed disks (11 MB of data in sparse files), starts
  the simulator and types what an operator typed: `START COS_117 DEADSTART` and `STATION` on
  the kernel console; `LOGON`, the replies to STARTUP, `CLASS,ALL,ON`, `LIMIT,5` and `STATUS`
  on the station. COS is up after about 40 s. Visitors see it happen; their keys count from then on.
- **Sleep.** A terminal sends a NUL a second. The daemon SIGSTOPs the bridge of a station
  nobody watches; 6 s after the last bridge falls silent the simulator is SIGSTOPped too.
- **A terminal is never waited for.** What is sent to one does not block: a terminal that is
  stopped, or slower than its line, misses it and gets the whole picture with its next heartbeat.
  Until 2026-12-27 the keeper waited, held the console's lock meanwhile, and the whole machine hung.
- **A start that is stuck** begins again after 10 minutes. `labctl health` asks the keeper, and both
  stations are unhealthy when it does not answer or has been starting for 3 minutes.
- **Reset.** A station's relaunch asks for a fresh machine. The keeper answers `fresh` (nobody has
  typed), `reset`, or `kept` when somebody has typed at the other console in the last 10 minutes.
- **Print.** The simulator appends to `pr0.txt`; 1.5 s after the last line the keeper cuts it
  into printouts. Lines are 132 characters; a line of 1056 `X` and spaces is one raster line at
  100 dots an inch, which is how the banner page draws the Cray.

## What the patch does

- **The clock.** The I/O Subsystem takes the time from the low 16 bits of a counter at each
  interrupt, and they go round in 1.6 ms. The simulator looked at the time so seldom that nine
  interrupts in ten were lost: the clock, all delays and the screens ran at a tenth of their
  speed. Now the counter waits at the next interrupt and late interrupts follow one another.
  Of a longer stop (a sleeping machine) only 250 ms are made up for, so its clock falls behind.
  The day clock on the expander falls behind with it, or the kernel console warns of
  `MAXIMUM DRIFT EXCEEDED` a minute after each sleep.
- **The load.** The loop rests 0.9 ms after every 150 rounds when no key, sector or printed line
  has come for 2 s: a third of a core instead of a whole one. A job at work gets the whole core.
- `clock_gettime` in place of three system calls for each reading of the time.

## Traps

- All eight console ports must have a listener, or the simulator blocks on the one without.
- The simulator takes the next free port when a console's is taken. A machine started anew at once
  finds the ports of the old connections still held, so the patch lets it take them again. Without
  that the consoles move to other numbers and the keeper talks to nobody (seen 2026-12-26).
- The simulator does not end for a TERM. Its disks are a copy, so the keeper kills it.
- The disks lack Cray's `CHARGES`, which every job calls at its end; without the empty one the
  jobs fetch, each printout ends in `JOB STEP ABORTED`.
- The buffer memory is lost with the power, so every deadstart asks about `BMR-0-20`; the answer
  is `CONTINUE`. The first start after an installation needs `GENCAT` done.
- `SUBMIT` while the previous job is still being staged answers `NO INPUT STREAM ASSIGNABLE`.
- Interactive COS works: `IAIOP LOG` on the kernel console, `IACON` and `/LOGON` on the station,
  then `ACCOUNT,AC=CRAY,APW=XYZZY,UPW=QUASAR.` Programs that write to `$OUT` need `ASSIGN` there first.

## Rights

The simulator is under the H-Storm Non-Commercial License: use without financial gain, with the
acknowledgment "This product includes H-Storm technology developed by Andras Tantos and Modular
Circuits", which stands on both stations' cards. COS 1.17 is Cray's own. The images are public in
the simulator's repository, but no leave from Cray or HPE was found. The museum's owner was told so and
opened both stations to everyone on 2026-12-26. An admin can close them at `/admin/machines`.

## The printer in the 3D hall

`/prints/crayconsole` lists the newest printouts and gives them as text (whoever may use the consoles
may read them, as there is one machine for all). The hall draws the pages and lets them run out of the
Gould 5000's slot at its 1,200 lines a minute. How, and how another machine gets a printer:
[`MACHINE-PRINTERS.md`](MACHINE-PRINTERS.md).
