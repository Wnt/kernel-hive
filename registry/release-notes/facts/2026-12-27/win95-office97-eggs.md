# win95 — facts for release notes

**What changed:** the two hidden games in Microsoft Office 97 now work on the
Windows 95 station: the flight simulator inside Excel 97 and the pinball table
inside Word 97. Both used to start as half a screen of garbled colour.

**Since:** 21 December 2026, at /os/win95.

**What a visitor can do:**

- Excel 97 flight simulator: open Excel, press F5, type `X97:L97`, Enter, press
  Tab, then hold Ctrl+Shift and click the Chart Wizard button on the toolbar.
  A purple landscape under a sunset horizon; the mouse steers, Esc leaves.
- Word 97 pinball: open Word, a new document, type `Blue`, select the word, give
  it Format > Font: Bold and the colour Blue, type one space after it, open
  Help > About Microsoft Word, then hold Ctrl+Shift and click the Word icon.
  Z and M are the flippers, Esc leaves.

**Why it was broken, and how it was fixed:** both games ask Windows for a
640x480 screen in 256 colours. The station's display driver could change the
resolution on the fly but not the colour depth, so the games drew 8-bit pixels
onto a 16-bit screen. The station now runs a different display driver, the open
source vmdisp9x by JHRobotics (MIT), on the same emulated graphics card. Nothing
about the games or Office was patched: they run as they did on a real PC.

**What stayed the same:** the 1280x1024 High Color desktop, smooth dragging of
whole windows with their contents, ICQ, the DOS games (Duke Nukem 3D, GTA).

**Not claimed:** Doom95 does not work on this station, before or after.
