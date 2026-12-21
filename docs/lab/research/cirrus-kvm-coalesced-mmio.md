# Cirrus GD5446 under KVM: the "driver deadlock" is QEMU coalescing the BitBLT registers

**Status: root cause found and a fix built and booted on a clone, 2026-12-21. Not
shipped, no station uses it.** It was one lane of the race for the win95 Office 97
easter eggs; the vmdisp9x display driver won that race on the unchanged `-vga std`
device ([`docs/guests/win9x.md`](../../guests/win9x.md)), so this lane was stopped
with its result in hand. It is written up because it overturns a finding three
station docs lean on, and because the next Cirrus question in the fleet starts here.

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
the 256 bytes of BitBLT registers. Against the lab's QEMU fork at `72825889f8`
(11.0.2 plus the series in `streamhost/qemu-patches/`):

```diff
diff --git a/hw/display/cirrus_vga.c b/hw/display/cirrus_vga.c
index 3cb90d7dc2..474b6ae01c 100644
--- a/hw/display/cirrus_vga.c
+++ b/hw/display/cirrus_vga.c
@@ -2917,7 +2917,17 @@ void cirrus_init_common(CirrusVGAState *s, Object *owner,
                                         0x000a0000,
                                         &s->low_mem_container,
                                         1);
-    memory_region_set_coalescing(&s->low_mem);
+    /*
+     * Coalesce the legacy VGA window, but NOT the BitBLT MMIO registers at
+     * 0xb8000-0xb80ff (offset 0x18000).  A coalesced write to BLT DEST ADDR
+     * (autostart) or BLT STATUS (start) is only queued under KVM; the
+     * CPU-to-video source data the driver writes next goes to the still
+     * directly-mapped linear VRAM without an exit and is lost, and the blit
+     * then starts on the next flush and waits forever for that data with
+     * GR31 BUSY set (Windows 95 cirrusmm.drv spins on it).
+     */
+    memory_region_add_coalescing(&s->low_mem, 0, 0x18000);
+    memory_region_add_coalescing(&s->low_mem, 0x18100, 0x20000 - 0x18100);
 
     /* I/O handler for LFB */
     memory_region_init_io(&s->cirrus_linear_io, owner, &cirrus_linear_io_ops, s,
```

Built (`x86_64-softmmu`) and cold-booted with the win95 golden's disk under KVM
on `-vga cirrus`: the dialog that never painted its body paints, Date/Time
Properties follows, the desktop comes up at 1280x1024 with text everywhere, and
the vCPU idles in `HLT` with GR31 = `0x80`.

**Not verified:** which driver is bound and at what depth, the modes it offers,
DirectDraw mode switching (the eggs), full-window drag, and any guest other than
Windows 95. The patch is not in `streamhost/qemu-patches/` because nothing built
from that series has been proven with it; the next free number there is 0012.

## Where it probably matters

- **Not win311.** Its Cirrus trial (`docs/guests/win9x.md`, *Win311 Cirrus
  high-resolution clone trial*) lost glyphs too, but it ran under **TCG**, where
  nothing is coalesced. That is a different bug; this patch should not be
  expected to fix it.
- **Not, evidently, the Cirrus stations that already run under KVM** (nt4,
  os213, qnx, the Linux and BSD guests and others): they work today on the same
  device. The path needs a driver that programs the BitBLT registers through the
  memory-mapped window and then feeds a blit from system memory, which is what
  Windows 95's `cirrusmm.drv` does for every glyph. Register access through I/O
  ports is never coalesced. That is an inference from the mechanism, not a survey
  of those drivers.
- **Any future Win9x guest on `-vga cirrus` under KVM**, which is the case this
  finding reopens.
- **Upstream.** This reads as an upstream QEMU bug, present at least in 11.0.2.
  Check current upstream and its tracker before sending the patch.

## Reproduce

A clone of win95 with the launcher's `-vga std` changed to `-vga cirrus`, stock
`qemu-system-x86_64`, KVM: Windows redetects the card, binds its own Cirrus
driver and hangs painting the first dialog. `info registers` shows the `EIP`
above; `xp /4xb 0xb8040` shows GR31. The same clone on the patched binary
(`-L /usr/share/kvm`) reaches the desktop.
