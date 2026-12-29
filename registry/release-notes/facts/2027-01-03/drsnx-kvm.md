# drsnx: facts for release notes

**What changed for visitors:** programs on the ICL DRS/NX 7 run up to twenty times as fast. xtetris keeps its old speed. Windows
are drawn 4 to 44 times faster than in the first KVM version.

**Under the hood:** the machine moved from software emulation to KVM with the same checkpoint. QEMU learned three things for
that: to enter a checkpoint that was saved in emulation, to keep its timer running, and to move a whole disk sector
at once. A counting loop in awk went from 3.60 s to 0.16 s. The graphics card
shows its memory through a 64K window that the X server moves all the time; each move used to rebuild KVM's memory map,
and now moves one mapping instead. Scrolling 500x500 pixels went from 46 ms to 3.6 ms.

Links: https://kernelhive.madekivi.fi/os/drsnx
