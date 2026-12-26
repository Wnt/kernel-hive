---
title: DEC PDP-7
subtitle: 1964 · The machine Unix was born on
hero: /posters/pdp7/desktop.webp
images:
  - src: /posters/pdp7/machine.webp
    alt: The PDP-7 with its cabinets, its console and the Teletype
    caption: The machine as it stands in the hall of this museum.
  - src: /posters/pdp7/desktop.webp
    alt: A Teletype's paper with a list of files, a compilation and the line HELLO, WORLD!; beside it a card of commands
    caption: Unix of 1969 on the paper of the Teletype. A program in B has just been compiled and run.
  - src: /posters/pdp7/space-travel.webp
    alt: A green circle, the Earth, in a square of thin lines on a dark screen
    caption: Space Travel. The ship has left the Earth and is turning.
---
## Origins

The PDP-7 was a cheaper follower of the PDP-1, bought for laboratories and for work with displays. One of them
stood little used at Bell Labs in New Jersey.

Ken Thompson had written Space Travel, a game in which one flies through the solar system. On the company's
large computer a round of it cost real money, so he moved it to the PDP-7. Then he began to write the programs
he missed there: a file system, a shell, an editor. In 1969 that was Unix.

## Significance

Much of what a Unix user types today is already here: `ls`, `cat`, `ed`, a shell that takes its input from a file
with `<`. The kernel is a few files of assembler, `s1.s` to `s8.s`, and you can print them on the paper with `cat`.

The system survived as printed listings. The pdp7-unix project typed them in, and wrote a few small commands of
its own, such as `date`. Its compiler for the language B is from 2016.

## What you're looking at

The large sheet is the paper of a Teletype. It printed capitals only, whatever you typed. On the right are the
display of the machine and a card of commands. You are logged in as Ken.

- **ls** shows the files, **cat notes** prints one.
- **sh <make** compiles the program `hello.b`, and **a.out** runs it. That takes about ten seconds.
- **st** starts Space Travel on the display. The arrows thrust and turn, + and - change the scale, R begins
  again and Q goes back to Unix.
- **Esc** stops a program, and **Page Up** looks back on the paper.

The Teletype here prints three times as fast as a real one, and Unix runs four times as fast. Space Travel runs at
about the speed of the real machine. Each start begins from a fresh disk, and the date from 1 January 1970.

## Who made it

- **Unix and Space Travel:** Ken Thompson and Dennis Ritchie at Bell Labs. The printed listings were scanned by Norman
  Wilson and are in the Unix Archive of the Unix Heritage Society, tuhs.org. The rights to them belong to Micro Focus.
- **The restoration:** the pdp7-unix project, github.com/DoctorWkt/pdp7-unix, under the GPL. Its tools are by Warren
  Toomey, with work by Phil Budne; the B compiler is by Robert Swierczek.
- **The processor:** SIMH's 18-bit PDP simulator by Robert M. Supnik, here from the Open SIMH project.
- **The museum's own:** the window with the paper, the display and the card, and the drawing of the display's lines in SIMH.
