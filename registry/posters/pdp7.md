---
title: DEC PDP-7
subtitle: 1964 · The machine Unix was born on
hero: /posters/pdp7/desktop.webp
images:
  - src: /posters/pdp7/machine.webp
    alt: The PDP-7 with its cabinets, its console and the Teletype
    caption: The machine as it stands in the hall of this museum.
  - src: /posters/pdp7/desktop.webp
    alt: A Teletype's paper with a list of files, a compilation and the line HELLO, WORLD!; beside it a green circle, the Earth, in a square of thin lines on a dark screen
    caption: Unix of 1969 on the paper of the Teletype. A program in B has been compiled and run, and Space Travel is on the round screen.
  - src: /posters/pdp7/graphic2.webp
    alt: A tall narrow cabinet with a round screen that leans back over a small table; on the table a keyboard, eight square buttons and a light pen
    caption: Bell Labs' GRAPHIC-2, the display beside the computer. No photograph of it is known, so the museum's model follows DEC's monitor of the same type and a light pen in a film of 1968.
  - src: /posters/pdp7/space-travel.webp
    alt: A green circle, the Earth, in a square of thin lines on a dark screen
    caption: Space Travel. The ship has left the Earth and is turning.
---
## Origins

The PDP-7 was a cheaper follower of the PDP-1, bought for laboratories and for work with displays. It cost 72,000
dollars, and 120 were sold. One of them stood little used at Bell Labs in New Jersey.

Ken Thompson had written Space Travel, a game in which one flies through the solar system. On the company's
large computer a round of it cost real money, so he moved it to the PDP-7. Then he began to write the programs
he missed there: a file system, a shell, an editor. In 1969 that was Unix.

## Significance

Much of what a Unix user types today is already here: `ls`, `cat`, `ed`, a shell that takes its input from a file
with `<`. The kernel is a few files of assembler, `s1.s` to `s8.s`, and you can print them on the paper with `cat`.

The system survived as printed listings. The pdp7-unix project typed them in, and wrote a few small commands of
its own, such as `date`. Its compiler for the language B is from 2016.

## The round screen: GRAPHIC-2

The tall cabinet with the round screen is a machine of its own. GRAPHIC-2 was designed at Bell Labs in Murray Hill by
William Ninke, for engineers who wanted to work on a problem by drawing it on the screen, an electronic circuit for
example. A small computer beside the screen answered every move of the hand at once. The heavy sums, such as
how the circuit would behave, went over a telephone line to a large computer, and the answer came back as a picture.

Bell Labs made the electronics that draw and chose what lay on the table: a keyboard, eight buttons that a program
can light, and a light pen. The screen itself was a monitor of DEC, the Type 343. The papers that survive describe
GRAPHIC-2 with a later computer, the PDP-9. Dennis Ritchie, who worked on Unix with Thompson, wrote that this PDP-7
served as such a terminal too. Its good display is what drew Thompson to it.

## How the screen draws

A television sweeps its whole screen line by line, whether there is anything to show or not. GRAPHIC-2 lights only
the places where there is something to draw. The rest of the glass stays dark.

- **The picture is a list.** It lies in the computer's memory and says things like: go to this place, draw a line that
  way, write this letter. A second, small processor reads the list and steers the beam in the tube.
- **Everything is dots.** The beam can stop at 1,024 places across and 1,024 up and down. A line is a row of dots set so
  close that they run together, and each of them takes about a millionth of a second.
- **It is never finished.** A dot flashes blue-white, and its yellow-green glow fades within moments. At the end of the
  list the processor starts again from the top, many times a second, and the eye sees a steady picture. If the list is
  too long, the picture flickers.
- **The light pen does not write, it sees.** When the beam lights a dot under its tip, the pen reports the flash, and the
  display stops on the spot. The computer looks up what it was drawing just then, and so it knows what you point at.

Space Travel works this way: the game changes the list, and the screen follows. The light pen in the hall is part of the
model and does nothing here.

## What you're looking at

At the left is the paper of a Teletype, which printed capitals only, whatever you typed. At the right is what the round
screen shows. In the hall each is on its own machine. You are logged in as Ken.

- **ls** shows the files, **cat notes** prints one.
- **sh <make** compiles the program `hello.b`, and **a.out** runs it. That takes about ten seconds.
- **st** starts Space Travel on the display. The arrows thrust and turn, + and - change the scale, R begins
  again and Q goes back to Unix.
- **Tab** takes the keyboard to the round screen, where Unix answers too, and back to the Teletype.
- **Esc** stops a program, and **Page Up** looks back on the paper.

The Teletype here prints three times as fast as a real one, and Unix runs four times as fast. Space Travel runs at
about the speed of the real machine. Each start begins from a fresh disk, and the date from 1 January 1970.

## Who made it

- **Unix and Space Travel:** Ken Thompson and Dennis Ritchie at Bell Labs. The printed listings were scanned by Norman
  Wilson and are in the Unix Archive of the Unix Heritage Society, tuhs.org. The rights to them belong to Micro Focus.
- **The restoration:** the pdp7-unix project, github.com/DoctorWkt/pdp7-unix, under the GPL. Its tools are by Warren
  Toomey, with work by Phil Budne; the B compiler is by Robert Swierczek.
- **The processor:** SIMH's 18-bit PDP simulator by Robert M. Supnik, here from the Open SIMH project.
- **The museum's own:** the window with the paper and the display, and the drawing of the display's lines in SIMH.
