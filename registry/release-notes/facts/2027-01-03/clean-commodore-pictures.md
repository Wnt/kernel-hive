# clean-commodore-pictures: facts for release notes

**What changed for visitors:** the Commodores (64, 128, VIC-20, Plus/4, PET 2001, CBM 610) have sharp pixels: the
emulator no longer imitates a picture tube, as the tube in the hall does that. In GEOS on the Commodore 64 and on the
Apple IIe a menu stays open when it is clicked, and a double click opens an icon that is already selected.

**Under the hood:** VICE's CRT filter is off. Our VICE and LinApple read GEOS's own variables for the open menu, because
GEOS moves its pointer into a menu and an absolute pointer put it back. The C64's picture fills the 1702 as with a real one.

Links: https://kernelhive.madekivi.fi/os/c64, https://kernelhive.madekivi.fi/os/apple2
