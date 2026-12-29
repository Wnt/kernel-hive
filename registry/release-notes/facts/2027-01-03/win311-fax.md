# win311-fax: facts for release notes

**What changed for visitors:** Windows for Workgroups 3.11 faxes again. For a day it had answered its phone only now and then
and broken off every page it sent. Its Internet Explorer 5 now opens on the page Microsoft made in 1998 for Internet Explorer on
Windows 3.1.

**Under the hood:** two faults met on one phone line. Microsoft's fax program asks its modem for XON and XOFF and takes a
modem that simply stops reading for a dead one; the museum's telephone exchange now sends the XOFF. And Windows went to sleep in
the middle of a call, for up to ten seconds; a small program in the machine now keeps it awake while the line is open.

Links: https://kernelhive.madekivi.fi/os/win311
