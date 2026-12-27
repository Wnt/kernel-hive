---
title: Cray X-MP I/O console
subtitle: 1984 · the small computers that started the big one
hero: /posters/crayconsole/desktop.webp
images:
  - src: /posters/crayconsole/desktop.webp
    alt: A white-on-black terminal showing a list of devices with AMPEX 80, IOP-0 KERNEL VERSION 4.2.2, and the commands START COS_117 DEADSTART and STATION
    caption: The Cray has just been started from here. The list above names the terminals it expects, AMPEX 80.
---
## Origins

Steve Chen's team took the Cray-1, tightened its clock to 9.5 nanoseconds and put two
processors where there had been one. The X-MP was announced in 1982 and was the fastest computer
in the world from 1983 to 1985. The models of 1984 had one, two or four processors; an X-MP/48
like the one in this room could reach over 800 million calculations a second and cost about
15 million dollars, disks not included.

It was built to do nothing but compute. A cabinet of smaller processors beside it, the I/O
Subsystem, ran the disks, the tapes, the printer and the operators' screens, and other
computers collected the work of the users and sent it over.

## Significance

A computer this fast could not be allowed to wait for a disk. So it never touched one: the I/O
Subsystem did, two to four processors of 16 bits with a memory of their own, and the Cray found its
data ready in a fast buffer. That division of labour is in every computer now, down to the
controller inside a disk.

The I/O Subsystem was also the only thing that could start the machine. It loaded the operating system
into the Cray's memory and let it go. That was called a deadstart, and it was done by hand, from here.

The system survived on one disk pack. A former Cray employee had kept it, Chris Fenton built a
reader for it and copied it, and Andras Tantos wrote the simulator that made it start again. It is
release 1.17 of the Cray Operating System, assembled in February 1989, five years younger than the
machine beside it. The replacement was already on its way: Cray's own Unix, UNICOS.

This product includes H-Storm technology developed by Andras Tantos and Modular Circuits.

## What you're looking at

The console of the first of the processors, IOP-0. There is no prompt; the cursor waits on an empty
line.

`START COS_117 DEADSTART` loaded the system into the Cray, and `STATION` opened the operator's
terminal on the other desk. Both were typed when this machine was last started, and both terminals show
the same running machine.

`HELP` lists the commands. `CONFIG` draws the channels of this processor and what hangs on each:
the expander with its printer, the fast channel to the Cray, and eight AMPEX 80, one of which is under
your hands. `FSTAT` lists the files it starts from; `JMANDEL` among them is the job to run at the
other desk.
