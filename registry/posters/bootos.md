---
title: bootOS
subtitle: 2019 · Oscar Toledo
facts:
  - Year: 2019
  - Family: Boot sector programs
  - Processor: Intel 8088 or newer
  - Memory: 64 MB
  - System: bootOS
  - Programs: Toledo Atomchess, Pillman, bootBASIC
  - Web browser: None
hero: /posters/bootos/desktop.webp
images:
  - src: /posters/bootos/desktop.webp
    alt: Four black screens in one picture, with a list of names, rows of coloured invaders, a blue maze with ghosts, and a chessboard made of letters
    caption: The list of what is on the floppy disk, and three of its programs. In the chess game, letters stand for the pieces.
  - src: /posters/bootos/dir.webp
    alt: White text on black, with the word dir and below it a column of 19 names from fbird to bootle
    caption: The command dir lists everything on the disk.
  - src: /posters/bootos/invaders.webp
    alt: Five rows of invaders in rainbow colours above five pale blue shields and a grey cannon
    caption: Invaders came first, a few weeks before the system it now runs on.
  - src: /posters/bootos/hello.webp
    alt: A column of names in white on black, ending with hello, and below it the words Hello, world
    caption: A new program called hello, typed in by hand, has joined the list and been run.
---

An operating system lets you see what is on a disk and start the programs you find there. This one does it in 512 bytes, about as much as the text of this paragraph. That is the size of a floppy disk's first sector, the piece a PC reads when it starts up, and bootOS fits inside it completely. According to the notes in the program, the Mexican programmer Oscar Toledo wrote it between six and ten in the evening on 21 July 2019, then spent the next day shortening it, correcting it and adding comments.

Every program on the disk is just as small, including one that plays chess. Toledo wrote that game in 2015, when friends on Twitter pushed him to answer somebody else's chess program of 487 bytes. It took him a day, and another day to find the mistakes. Only then did he look at the rival, and he was surprised to see it make illegal moves. His was six bytes shorter, but for months he didn't notice that the computer's bishops never moved diagonally upwards. They do now, though the game still accepts any move you type, legal or not.

There's no editor, so you add a program by typing its code as pairs of digits and letters. Three lines are enough for one that says hello.
