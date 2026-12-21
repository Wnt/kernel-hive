# win95 — facts for release notes

**What changed:** the two hidden games in Microsoft Office 97 now work on the
Windows 95 station: the flight simulator inside Excel 97 and the pinball table
inside Word 97. Both used to start as half a screen of garbled colour.

**Since:** 21 December 2026, at /os/win95.

**What a visitor can do:**

- Open the station menu (☰) and pick *Excel 97 flight simulator* or *Word 97
  pinball*. The menu opens Start > Run, types `flight` or `pinball` and presses
  Enter; the station then performs the secret steps itself, at a pace you can
  follow, and the game appears. Esc leaves either one.
- Or do it by hand, as people did in 1997. Excel: press F5, type `X97:L97`,
  Enter, press Tab, then hold Ctrl+Shift and click the Chart Wizard button on
  the toolbar. A purple landscape under a sunset horizon; the mouse steers.
- Word: a new document, type `Blue`, select the word, give it Format > Font:
  Bold and the colour Blue, type one space after it, open Help > About Microsoft
  Word, then hold Ctrl+Shift and click the Word icon. Z and M are the flippers.
- Doom95 (in `C:\GALLERY\DOOM95`) now plays full screen. It had been left set
  to a small window that only works on a 256-colour desktop.

**Why it was broken, and how it was fixed:** both games ask Windows for a
640x480 screen in 256 colours. The station's display driver could change the
resolution on the fly but not the colour depth, so the games drew 8-bit pixels
onto a 16-bit screen. The station now runs a different display driver, the open
source vmdisp9x by JHRobotics (MIT), on the same emulated graphics card. Nothing
about the games or Office was patched: they run as they did on a real PC.

**What stayed the same:** the 1280x1024 High Color desktop, smooth dragging of
whole windows with their contents, ICQ, the DOS games (Duke Nukem 3D, GTA).

**Also, for the technically curious:** an old lab finding, "the Windows 95
Cirrus Logic display driver deadlocks under KVM", turned out to be a bug in QEMU
and is fixed in the lab's QEMU fork (github.com/Wnt/qemu, branch `kernel-hive`).
No station uses that fix yet.

**Not claimed:** steering the flight simulator with the station's pointer was
not measured. Doom95's other screen sizes (320 x 200, 640 x 400) do not work on
this display driver; it is set to 640 x 480.
