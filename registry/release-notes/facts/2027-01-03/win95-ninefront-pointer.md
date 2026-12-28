# Windows 95 and 9front: the pointer answers at once

- Machines: win95, ninefront.
- Before: after a restart of the machine's service, the first visitor's pointer
  stood still for up to 40 seconds on Windows 95; after a reset the first
  movement was lost and a click could land in the wrong place.
- Now: the pointer moves from the first movement, after both.
- Cause: the streaming service kept calling a sleeping guest, and the guest had to
  work through the calls when it woke up. It calls only when there is something to say.
