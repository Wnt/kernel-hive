# kh-ptr after a restore: what is known (28 December 2026)

Notes for whoever carries the pointer engine (`kh-ptr.c`) to another QEMU. The museum still runs `/opt/qemu-lemu`, patches 0001 to 0010.
A build with 0011 to 0013 was tried on two stations and taken back: c3700 left the pointer in the corner, p5550q drew it 58 px left of and
5 px above its target after every restore. Patch 0014 has never been on a station.

## Certain

1. `loadvm` moves the pointer, the engine keeps its reckoned place. The error is constant: the checkpoint's place minus the previous target.
   It heals only when the engine already knows the hotspot of the cursor image in the checkpoint.
2. What the old engine does is decided in the first restore of the process. The guest is stopped until then, so homing starts there.
3. A slow guest leaves the first homing unfinished. After that the pointer may stay beside its target for good.
4. A slow guest reads homing's movement to and fro as one batch. The engine sees no motion, and the moves wait until the daemon's
   acknowledgement deadline passes ("ack deadline passed" in the station's log).

## Not proven

- Why the c3700 checkpoint with the pointer in the corner failed on the station and not on the Mac. "Homing that begins in the corner gets
  lost" was tested and is wrong: that checkpoint recovered better than the others.
- The -58,-5 of p5550q: never reproduced. +140 and +40 px were seen, once each.
- The cause of the jam. See the next section.

## The jam: the guest no longer hears its mouse

**On the station (28 December 2026, 16.24).** The old binary, the new launcher (tap on the retronet) and a checkpoint with the pointer at
(1000,860): 0 of 20 pictures hit. The pointer stood at exactly (1000,860) in every one, so it did not move at all, although the daemon had all
20 moves accepted and logged "ack deadline passed" once, before the first restore. The rest of the guest ran: `top` updated, Gaim signed on, the
text cursor blinked. It was so from the first restore on. The earlier picture of c3700 "in the corner" fits the same: that checkpoint has its
pointer in the corner. The old disk with the old launcher (`-nic user,model=tulip,restrict=on`) hit 20 of 20 with the same binary. Disk and
network differ between the two, so the pictures alone do not say which of them matters.

**On the Mac.** Seen in two container runs at half a core (patches 0013 and 0014); it outlived every later `loadvm`. Never seen with the native build.

**Read in the source (LEMU a90cf450), not measured.** The mouse and the keyboard are USB. The interrupt goes OHCI, PC87560 PIC input 1, INTA of
the USB function, Elroy input of slot 2. The tulip card does not pass through the PIC: it has its own Elroy input. What a `loadvm` into a running
process restores:

| State | Restored |
|---|---|
| OHCI registers, the PCI pin state of the USB function, the bus's interrupt counts | yes |
| Elroy `ilr` and redirection registers | yes |
| Elroy `irq_level` | only if it was not 0 in the checkpoint; else the value of before the load stays |
| PIC `imr`, `irr`, `isr`, `line`, `elcr`, `irq_level` | **no** |

Two ways to a permanent jam follow. If the load comes while a USB interrupt waits, `irr` and the PIC's `irq_level` stay 1 while the PCI pin goes
back to 0: the PIC takes its output for raised already and never raises it again. If it comes while the guest serves the interrupt, `isr` stays set,
and the restored guest never sends the EOI. Both outlive later loads. The network would matter only indirectly: packets that waited for the
stopped guest keep it busy in its first milliseconds, just when `cont` and `loadvm` follow each other. That part is a guess.

**Measured.** After a restore into a new process `elcr` reads 00 while the guest's register 67h is 82, with both checkpoints tried. That is the
missing state, not yet the jam.

**Not done.** The jam has not been provoked on purpose, and `pc87560-pic-vmstate-draft.py SOURCE_TREE` compiles and has not been run. A build that
saves the PIC proves the cause only if the same station fails without it and works with it.

## Reproduction

Order of events, as on a station: start with `-loadvm golden -S`; the daemon sends `UP1`, `UP2`, `UP3`, `MOVEA 0 0`; then `cont` and `loadvm golden`,
3 s, `MOVEA 800 850`, 1 s, picture, `MOVEA 1100 850`, 1 s, picture. Repeat from `cont`.

- **Certain, at full speed, old engine:** a checkpoint saved with the pointer on an image the engine has not measured. For c3700: at (998,665).
  The first restore hits, every later one is (-104,-186) off.
- **Slow guest:** the same with the process held to 0.1 core (SIGSTOP and SIGCONT in 100 ms periods). The first homing stays unfinished.
- **The jam, not certain:** 0.5 core, the real streamhost, ten restores.

Pictures that hit, c3700, old engine, native arm64 build, no streamhost:

| Cores | pointer at (1000,860), known image | in the corner | at (998,665), unknown image |
|---|---|---|---|
| 1 | 6/6 | 6/6 | 2/6 |
| 0.5 | 24/24 | 24/24 | 8/24 |
| 0.2 | 24/24 | 24/24 | 8/24 |
| 0.1 | 1/12 | 10/12 | not run |

## The patches (they act only with `reject-short=on`)

| Patch | Cures | Does not cure |
|---|---|---|
| 0011 | a stop short of the corner taken for the corner | restores |
| 0012 | sees a restore, then reads the place or homes again | a slow guest: 0/8 and 5/20 at half a core |
| 0013 | leaves the corner again when the image changes at the target | anything else |
| 0014 | waits for a slow guest: 6/10, 2/20, 6/6, 17/18, 16/18 at half a core | 0.2 core (0/8), the jam |

At two cores: c3700 28/30 with 0013 and 20/20 with 0014, p5550q 19/20 and 20/20 (within 2 px, without a network).

A test without the streamhost and right after the start proves nothing: 0011 to 0013 passed 72 of 72 that way and failed on the station.
