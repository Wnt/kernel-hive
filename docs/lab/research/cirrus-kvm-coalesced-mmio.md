# Cirrus GD5446 under KVM: the "driver deadlock" is QEMU coalescing the BitBLT registers

**Status: fixed in the lab's QEMU fork, 2026-12-21.** Patch
[`0012-cirrus-no-coalesce-blt-mmio`](../../../streamhost/qemu-patches/0012-cirrus-no-coalesce-blt-mmio.patch),
published as `Wnt/qemu@kernel-hive` 67f7e8b1e9. No station uses it yet: win95
stays on `-vga std` with the vmdisp9x driver ([`docs/guests/win9x.md`](../../guests/win9x.md)),
which won the race for the Office 97 easter eggs. `-vga cirrus` under KVM is now
an open route for a Win9x guest, on a build made from the fork. The stock
pve-qemu binary does not carry the patch.

## What the fleet believed

"Windows 95's Cirrus Logic 5446 driver deadlocks under KVM." First recorded
2026-07-04 (`docs/guests/win9x.md`, TL;DR), reproduced 2026-07-15
(`docs/guests/win95-drag-smoothness.md` §(c)): the desktop's first dialog paints
its frame and never its body, one vCPU spins in 16-bit ring 3 at `EIP=00001647`.
The driver was blamed, `-vga cirrus` was ruled out for KVM guests, and win95
moved to Standard VGA and later to VBE drivers.

## What is actually happening

The spin is `test byte gs:[0x40],1 ; jnz`: the driver polling **GR31, BLT status
BUSY**, at physical `0xB8040`, the Cirrus memory-mapped BitBLT registers. Read
over the monitor, GR31 is `0x81` (AUTOSTART and BUSY) and the BLT registers still
describe the previous operation: a 6x9 colour-expand glyph blit with a
system-memory source. QEMU is waiting for nine bytes of glyph data that the guest
has already written.

`hw/display/cirrus_vga.c` marks the whole legacy window `0xA0000-0xBFFFF` as
coalesced MMIO, and that window includes the BitBLT registers at
`0xB8000-0xB80FF`. Under KVM a coalesced write does not exit to QEMU; it is
queued. So the sequence the driver performs, correct on real hardware, goes wrong:

1. The driver writes the BLT registers, the last of them the autostart byte.
   Queued, not delivered.
2. The driver writes the glyph data to the linear framebuffer. QEMU has not seen
   the blit start, so the framebuffer is still mapped as plain RAM: the bytes land
   in video memory, no exit.
3. The driver reads GR31. The read exits, the queue is flushed, the blit starts
   NOW, sets BUSY, and waits for source data that will never come again.

TCG has no coalesced MMIO, which is why the same image ran under TCG. Nothing in
the mechanism depends on colour depth, on a warm restart or on
`kernel-irqchip`; the 2026-07 notes that tie it to selecting 256 colours saw it
on the first boot that used the accelerated path.

## The fix

Keep the coalescing (it is what makes planar VGA writes cheap) everywhere except
the 256 bytes of BitBLT registers: two `memory_region_add_coalescing()` ranges in
`cirrus_init_common()` in place of the one `memory_region_set_coalescing()`. The
patch file carries the diff and the commit message.

## Proof

Two clones of win95, each cold-booted from the golden's disk state with the
launcher's `-vga std` changed to `-vga cirrus`, KVM, 2026-12-21:

| | stock pve-qemu 11.0.2 | fork build at 67f7e8b1e9 (`-L /usr/share/kvm`) |
|---|---|---|
| desktop | never: the UI agent does not answer | up, agent answers `screen=1280x1024x16` |
| vCPU | spinning, `CS:EIP=206f:1117`, `HLT=0` | idle, `HLT=1` |
| GR31 (`xp /1xb 0xb8040`) | `0x81` (AUTOSTART, BUSY) | `0x80` |
| driver | | Windows binds its own *Cirrus Logic 5446 PCI*, `display.drv=pnpdrvr.drv`, 1280x1024 High Color kept from the registry |
| Excel 97 flight simulator | | switches to 640x480 and renders, colours right, on Windows 95's stock Cirrus driver |

So on this card Windows 95 needs no third-party display driver for a DirectDraw
mode switch. That is the case for the route: a period driver on a period card.

**Other Cirrus guests are not disturbed.** The suse64 golden (SuSE 6.4, XFree86
on `-vga cirrus`, KVM, fork-built QEMU) was restored on two clones, one on the
station's own `/opt/qemu-beos` build and one on the patched build. The restored
frames are identical, and after the same keys on both (an xterm opened, a long
listing scrolled) they are identical again (SSIM 1 both times). The patch adds
no device state, so a golden captured before it restores after it.

**Not verified:** Word's pinball, the other modes the Cirrus driver offers,
full-window drag at 1280x1024, GTA and Duke3D, and any Win9x guest other than
Windows 95. A station that moves to this route checks those on its own clone,
and it is a device-set change: a cold boot (Windows redetects the card by
itself) and a new golden.

## Using it

Build from the fork, as `scripts/build-guests/tiles/rhapsody.sh` does for its
station (clone `--branch kernel-hive`, `configure --target-list=x86_64-softmmu
--enable-kvm --enable-dbus-display --enable-slirp`, `--prefix=/opt/qemu-<station>`),
and point the station's launcher at that binary with `-vga cirrus`. The firmware
files come from the prefix after `ninja install`, or from pve-qemu's with
`-L /usr/share/kvm`.

## Where it probably matters

- **Not win311.** Its Cirrus trial (`docs/guests/win9x.md`, *Win311 Cirrus
  high-resolution clone trial*) lost glyphs too, but it ran under **TCG**, where
  nothing is coalesced. That is a different bug; this patch should not be
  expected to fix it.
- **Not the Cirrus stations that already run under KVM** (nt4, os213, qnx,
  suse64, the other Linux and BSD guests): they work on the same device without
  it. The path needs a driver that programs the BitBLT registers through the
  memory-mapped window and then feeds a blit from system memory, which is what
  Windows 95's `cirrusmm.drv` does for every glyph. Register access through I/O
  ports is never coalesced. The fork-built ones (freebsd411, netbsd14, suse64,
  os213) pick the patch up at their next rebuild; suse64 is the one checked.
- **Any Win9x guest on `-vga cirrus` under KVM**, which is the case this
  finding reopens.
- **Upstream.** This reads as an upstream QEMU bug, present at least in 11.0.2.
  Check current upstream and its tracker before sending the patch.

## Reproduce

A clone of win95 with the launcher's `-vga std` changed to `-vga cirrus`, stock
`qemu-system-x86_64`, KVM: Windows redetects the card, binds its own Cirrus
driver and hangs painting the first dialog. `info registers` shows the vCPU
spinning; `xp /1xb 0xb8040` shows GR31. The same clone on a fork build reaches
the desktop.
