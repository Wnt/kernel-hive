# rhapsody mouse button: facts for release notes

**What changed for visitors:** on Rhapsody a mouse button that you hold stays down. Before, a window or a slider could
slip out of the hand in the middle of a drag.

**Under the hood:** the faults are Apple's own, in two drivers of 1998. The mouse driver throws a half-read message
away when more than a quarter of a second has passed. The system's clock sometimes steps back by a hundredth of a second,
and the driver read a negative time as a very long one. The keyboard driver sometimes took a byte that was meant for the mouse.
Either way the mouse driver read the next messages one byte off, and saw no button. The repair is three short patches to the
machine code of the drivers.

Links: https://kernelhive.madekivi.fi/os/rhapsody
