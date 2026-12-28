# xserve: facts for release notes

**What changed for visitors:** an Apple Xserve with Mac OS X Server 10.5 Leopard of 2007. You are the operator of a small
invented print studio: stop and start its chat server in Server Admin, look up its people in Workgroup Manager, and open the
page the server hands out in Safari. The machine in the hall is the Intel model of 2008; the emulated one is an Xserve G4. Since 28 December its screen is larger, 1680 by 1050, and it is on the museum's own network: Safari
opens the old web, iChat has HiveBot in its list, and Print leads to the museum's HP printer.

**Under the hood:** QEMU's PowerPC Mac under the name of an Xserve, on the same emulator as the Power Mac G4 Cube. Its
network port passes a short list of traffic to two machines, and nothing else. A reset restores a saved state of the machine.

Links: https://kernelhive.madekivi.fi/os/xserve
