# alto-dover: facts for release notes

**What changed for visitors:** the Xerox Alto has its printer. Print from Bravo, and the page comes out of a Dover beside
the Alto in the 3D hall about half a minute later. The Dover was the laser printer that Xerox PARC built for its own
Altos in 1976. A page of the Alto's paper guide tells how to print.

**Under the hood:** nothing of the printing is imitated. Bravo sends its page over the Alto's Ethernet to a second Alto,
which runs Spruce, Xerox's own print server, with its Orbit board and the Dover emulated behind it. The second Alto sleeps
until a page comes. The Alto itself now takes a third less of the host, and no longer loses a letter when the host is busy.
