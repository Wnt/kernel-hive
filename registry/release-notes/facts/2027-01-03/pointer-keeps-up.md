# rhapsody, oberon, os213, pcgeos, g4cube: facts for release notes

**What changed for visitors:** on Rhapsody, Oberon, OS/2 1.3, PC/GEOS and the Power Mac G4 Cube the pointer now moves along
with the hand, and so does a window that you drag. Before, it stood still until the hand stopped and then jumped.

**Under the hood:** the museum's own pointer device in QEMU waited for the guest to confirm a position, and every new
position restarted the wait. BeOS had the same fault. In a one-second sweep Oberon's pointer was 245 pixels behind on
average; now it is under one. Rhapsody needed one thing more: its mouse driver sometimes loses a byte when the machine is
busy and then reads every packet shifted, 28 pixels off. The pointer device now notices and sends one spare byte.

Links: https://kernelhive.madekivi.fi/os/rhapsody https://kernelhive.madekivi.fi/os/oberon https://kernelhive.madekivi.fi/os/os213
