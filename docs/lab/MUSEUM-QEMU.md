# One QEMU for every QEMU station

All QEMU stations are moving to one build: branch `museum` of
[github.com/Wnt/qemu](https://github.com/Wnt/qemu). Its `MUSEUM.md` lists what is in
the branch and what is left out on purpose. The recipe is
`scripts/provision/build-museum-qemu.sh`, run on labhost:

```bash
flock /data/vms/sandbox/kh-raskas.lock nice -n 19 scripts/provision/build-museum-qemu.sh build
scripts/provision/build-museum-qemu.sh install /opt/qemu-museum-8
```

A new build gets the next number and never replaces an old directory, because a checkpoint, its
binary and its device set are one combination (AGENTS.md rule 6). A directory is removed when no
launcher names it any more.

## What the public branch does not carry

| What | Where a build gets it |
|---|---|
| Sun OpenBoot images (Ultra 5, SunBlade and others) | `LOCAL_FIRMWARE`, on labhost only |
| OpenBIOS for the Power Mac G5 and for `mac99` with Screamer sound | the same directory; built from their public sources |
| Firmware of the HP M477 | the printer's package on labhost |
| The M477's delta-row codec | `LOCAL_SOURCE`, on labhost only |
| The M477's list of busy-wait loops | `/data/vms/streamhost/assets/qemu-museum/m477-spin-table.txt`, given as `-M hp-neptune,spin-table=FILE` |
| The qtests of the M477's devices | `/data/vms/streamhost/assets/qemu-museum/m477-tests.diff` |

## Moving a station

Work on a clone first (`clone-guard`), then on the station. Change the binary, and the four things
below where they apply. Nothing else in the launcher changes in the same step.

1. **Machine type is pinned.** The aliases `pc` and `q35` follow the QEMU version. A checkpoint from
   11.0.2 needs `pc-i440fx-11.0` or `pc-q35-11.0`. `-M ...+pve0` is not known here; drop the suffix.
2. **CPU type is explicit.** The Proxmox build defaults to `kvm64` and `kvm32`, QEMU to `qemu64` and
   `qemu32`. A launcher without `-cpu` gets the old default written out.
3. **Firmware comes from the old build.** The size of a ROM is part of the checkpoint. Keep `-L` on the
   old `share` directory for as long as the old checkpoint is in use.
4. **32-bit and 64-bit x86 differ.** A checkpoint from `qemu-system-i386` loads only in
   `qemu-system-i386`. In `/opt/qemu-station` that name is a link to `qemu-system-x86_64`, so its stations
   go to `qemu-system-x86_64` here, with `-cpu kvm64` where the launcher names no CPU.

If the checkpoint loads, keep it. If it does not, bring the machine up cold in the same scene and use
`checkpoint-guard recapture`. The old binary and the old checkpoint stay until the station is proven.

### The proof, per station

`scripts/dev/qemu-compat.py <station> --new /opt/qemu-museum-5`, run on labhost, makes the first
comparison: it clones the running station twice, once per build, gives both the same pointer and keys, and
puts the screens side by side. A station that was started cold and has a checkpoint needs `--golden`.

On the clone: the checkpoint restores, keys arrive, sound plays, the network answers. Then on the
station itself, through its own streamhost:

- a click lands right after the start, and again more than 60 seconds later;
- both hold over at least three restores.

A clone cannot show the pointer fault that this looks for: after a restore the pointer can be a
constant distance off, and only from the second restore on. If a click misses, put the old launcher
back at once and look for the cause on the clone.

## Known differences

- Sections named `pbs-state`, which the Proxmox build writes, are read and dropped.
- `aix432` needs `-M 40p,x-old-pci-slots=on`: LEMU moved the PCI bridge to another slot.
- `nt351`'s old checkpoint came from a build without patch 0005, which saved the wrong memory for its ISA
  Cirrus card. The new build loads it with a black screen and a running guest. `scripts/dev/vga-regs.py`
  copies the card's registers from a clone on the old build; after that `checkpoint-guard recapture`.
- `hpuxvue` needs `-M B160L,legacy-fw=on`: the CPU addresses of the B160L changed in LEMU, and without the
  option the old checkpoint loads but hangs.
- `solaris` needs `-L /opt/qemu-station/share/kvm`; the firmware directory it names is outside the
  confinement of the emulator.
- `PREP_TB_FREQ` is gone. The 40P sets the clock of its own 604, 15 MHz.

## What the numbers are

| Build | New in it |
|---|---|
| 3 | a network card hears again after a reset that follows a long pause; the BeBox idles; `qemu-system-ia64` |
| 4 | checkpoints of the BeBox, the Atari TT and the HP 9000/3xx; `aix432`'s arrow is right from the start |
| 5 | `kh-ptr`: the first reset after a start no longer moves every click by the way the arrow had gone |
| 6 | a packet that reaches an ne2000 card just before the driver's acknowledge no longer waits for the next one (the pointer stood still for 1 to 3 s on `suse64`, `redhat62` and `debian22`); the Atari TT's idle timer no longer takes a whole host core. Only the machines that need it name it; the rest stay on 5 |
| 7 | the pointer of `p5550q` no longer wanders when the cursor changes; a paused machine with the round-robin loop (`ALL CPUs/TCG`: the 68k and 32-bit PowerPC ones) no longer keeps its clock on and wakes thousands of times a second |
| 8 | Solaris on the UltraSPARC machines takes about half the processor time; `kh-ptr` with `linear=on` stays on its target when Xsun is busy (`v120` needs `reject-short=on` too); `usb-modem` for the Power Mac G5; `-global hp300-hi.tablet=on` gives `hp370` a tablet in place of the mouse; the Cirrus cards keep the colours of the hardware cursor in a checkpoint |
| 9 | old x86 systems on KVM: `-accel kvm,lenient-msrs=on` reads unknown MSRs as 0 for one machine only; a checkpoint made under TCG loads under KVM (task register, timer line of the PIC, FPU registers); string I/O and the Cirrus bank window cost less. Only the machines moved from TCG to KVM name it |
| 10 | `-accel tcg,keep-tbs=on`: a reset drops only the translated code of memory pages that it changed, so the machine is quick from the start. Tested on `win2008` alone, and only that names it. Not for ppc and mips, whose translations depend on more than the code |
| 11 | the AC97 card lets go of its interrupt line, so BeOS R5 has sound. i386 and x86_64 only; no machine names it |
| 12 | `kh-ramabs` keeps up while the pointer moves: before, the guest's pointer stood still until the visitor's hand stopped, and a dragged window with it. i386 and x86_64 only. `beos`, `oberon` and `os213` name it; `g4cube` gets it from 13. `aux` and `macos753` never had the fault: with `publish=crsrnew` every target is written at once. `settle-ms` is the time until a publish counts as lost and is repeated: 15 no longer counts the time in which the guest has not read the mouse. `rhapsody` cannot use this version: its mouse driver loses step under this pace, see 14 |
| 13 | an ET4000 under KVM draws three to ten times as fast: its memory window is mapped only when it stays put, so a bank change no longer costs a change of KVM's memory slots. All processors. `g4cube` runs it |
| 14 | an ET4000 under KVM draws 4 to 44 times faster than in 13: the bank window is a fixed memory slot on a second mapping of the video memory. `kh-ramabs` gets `ps2-resync=on`, for a PS/2 driver that loses its place in the packets (Rhapsody). i386, x86_64 and m68k only. `drsnx` and `rhapsody` run it |
| 15 | the bank window of 14 also for the standard VGA card (`-vga std`): PC/GEOS redraws a window in under 0.3 s, before in more than 3 s. `kh-ramabs` waits while the guest leaves the mouse unread, so a button release is no longer up to 0.6 s late, and gets `nudge-units-y` for a guest that scales y down (`pcgeos`: 2). `sb16,reset-irq=off` leaves out an interrupt pulse that Rhapsody's sound driver counts as a finished block. i386 and x86_64 only, built in a Debian 13 container. `pcgeos` runs it |
| 16 | the video hardware of the HP M477 computes a page's colours by runs of equal pixels: 1.2 to 27 times as fast a strip, byte for byte the same. arm only. `hpm477` runs it |
| 17 | not the branch `museum`: cat7's branch for old Power Macs with our patches in `streamhost/qemu-patches/copland-cat7/`. ppc only. Only `copland` runs it ([`copland.md`](../guests/copland.md)) |
