---
title: Cray X-MP operator station
subtitle: 1984 · where the work of the fastest computer in the world was fed in and watched
hero: /posters/craystation/desktop.webp
images:
  - src: /posters/craystation/desktop.webp
    alt: A white-on-black terminal showing CRAY SYSTEM STATUS with one job, JMANDEL, in the queue, and the commands typed below
    caption: A job in the queue. The columns are its number, name, class, state, priority, time used and memory.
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

Nobody sat at a Cray and used it. A user wrote a job: a few cards' worth of control statements, a
program and its data. The job waited in a queue with everybody else's, ran, and came back as paper.
A second of the machine was worth money, and the bill was the last page of the printout.

The speed came from vectors. One instruction told the machine to add or multiply up to 64 pairs of
numbers, and the results of one instruction flowed into the next before the first had finished.
FORTRAN compilers learned to find such loops by themselves, and weather forecasts, crash tests and
aircraft wings were computed this way.

The system survived on one disk pack. A former Cray employee had kept it, Chris Fenton built a
reader for it and copied it, and Andras Tantos wrote the simulator that made it start again. It is
release 1.17 of the Cray Operating System, assembled in February 1989, five years younger than the
machine beside it. The replacement was already on its way: Cray's own Unix, UNICOS.

This product includes H-Storm technology developed by Andras Tantos and Modular Circuits.

## What you're looking at

The operator station of COS, on a terminal of 24 lines. `STATUS` shows the queue, and it stays on the
screen and follows the work.

Type `SUBMIT,JMANDEL`. The job is staged, waits, runs and goes to the printer: watch the status word
change. The program computes the Mandelbrot set with vector instructions, 60 points at a time, and
prints it in letters and dots. The printout says how much of the machine it used: about a tenth of a
second. `SUBMIT,JAUDIT` prints a list of what is kept on the disks.

If the station answers `NO INPUT STREAM ASSIGNABLE`, the previous job is still on its way in. Type the
line again.
