# rhapsody, oberon, os213, pcgeos, g4cube: facts for release notes

**What changed for visitors:** on Rhapsody, Oberon, OS/2 1.3, PC/GEOS and the Power Mac G4 Cube the pointer now moves along
with the hand, and so does a window that you drag. Before, it stood still until the hand stopped and then jumped.

**Under the hood:** the museum's own pointer device in QEMU waited for the guest to confirm a position, and every new
position restarted the wait. BeOS had the same fault. In a one-second sweep Rhapsody's pointer was 197 pixels behind on
average; now it is under one.

Links: https://kernelhive.madekivi.fi/os/rhapsody https://kernelhive.madekivi.fi/os/os213

On Rhapsody the first version of this made clicks miss by 28 pixels while the machine was busy: its mouse driver had lost
its place in the mouse packets and needs 100 ms of silence to find it again. Fixed the same evening.
