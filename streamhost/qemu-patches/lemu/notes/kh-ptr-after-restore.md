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
- A jam that outlives every later `loadvm`, seen in two runs at half a core: the engine sends, the guest does not move. A lead: the mouse of
  c3700 is USB (OHCI), its interrupt goes through the PIC of the PC87560, and the PIC is not in the vmstate of `pc87560-superio`. After a restore
  `elcr` reads 00 while the guest's register 67h is 82. A stale `isr` or `line` could block the interrupt. The link to the jam is untested.
  `pc87560-pic-vmstate-draft.py SOURCE_TREE` compiles and has not been run.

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
