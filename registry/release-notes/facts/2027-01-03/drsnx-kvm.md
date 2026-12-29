# drsnx: facts for release notes

**What changed for visitors:** programs on the ICL DRS/NX 7 run up to twenty times as fast. xtetris keeps its old speed.

**Under the hood:** the machine moved from software emulation to KVM with the same checkpoint. QEMU learned three things for
that: to enter a checkpoint that was saved in emulation, to keep its timer running, and to move a whole disk sector
at once. A counting loop in awk went from 3.60 s to 0.16 s.

Links: https://kernelhive.madekivi.fi/os/drsnx
