# olo — facts for release notes

**What arrived:** Olo 2026.12.20, a desktop written in Rust for Wayland "in the
spirit of BeOS": a Deskbar, a Tracker file manager, yellow window tabs, its own
browser (Ladybird engine), terminal and login screen. It runs on Fedora 45 as a
normal installed system, put on by the project's own headless installer.

**Year:** 2026 (released 2026-12-20, the day before it was installed; the
newest thing in the museum, and a modern recreation of a 1990s idea).

**What a visitor can do:** drive a full desktop with the mouse and keyboard,
open the browser on the retronet's AltaVista-styled search page, open
terminals, browse files in Tracker, move windows around. Reset returns the
exact scene. Please do not lock the screen (Ctrl+Super+Q): Olo has no autologin
and the next visitor would meet a password prompt until the next reset.

**What was hard:** Olo wants a GPU and the box has none to lend; a virtual GPU
with 3D acceleration cannot be snapshotted, which would have meant no instant
reset. The compositor refuses a software renderer outright, and the login
screen gave up after three tries. Two environment variables put it on the
project's own test-seat path, where it composes on the CPU (llvmpipe): that is
not a supported configuration, and the desktop is correspondingly less smooth
than on real hardware. The first saved snapshot was 3.9 GiB because the guest's
page cache was full of freshly unpacked wallpapers; zeroing freed pages
(`init_on_free=1`) and dropping caches before saving brought it to 1.5 GiB.

**Network:** web plane only (10.99.0.51 on the retronet); no route to the
internet, no IM client of the period.

**Open:** audio unproven by ear; the guest clock resumes from the snapshot's
instant after every reset.
