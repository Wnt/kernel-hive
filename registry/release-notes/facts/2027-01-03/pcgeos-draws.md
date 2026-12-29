# pcgeos: facts for release notes

**What changed for visitors:** PC/GEOS redraws a window right after you let go of it. Before, moving the WORLD window took
more than three seconds to draw.

**Under the hood:** GEOS draws through a 64 KB window onto the video memory and moves that window all the time. Every move
made KVM change a memory slot, which costs about 0.7 ms and a round of page faults. Now the window is one fixed slot, and
only the host's own mapping behind it moves. The ICL workstation got the same change earlier for its ET4000 card.

Links: https://kernelhive.madekivi.fi/os/pcgeos
