---
title: MINIX 2
subtitle: 1997 · Andrew S. Tanenbaum
facts:
  - Year: 1997, this version from 2003
  - Family: Unix
  - Processor: Intel-compatible PC, 32-bit
  - Memory: 32 MB
  - System: MINIX 2.0.4
  - Programs: mined, Life, a C compiler
  - Web browser: None
hero: /posters/minix2/desktop.webp
images:
  - src: /posters/minix2/desktop.webp
    alt: Four lines of large grey text on a black screen, with the system's name, a list of twelve names and a line to type on
    caption: Below the version number are the files and folders that make up the system's source code.
---

Andrew Tanenbaum, a professor in Amsterdam, used to teach his students from a book that explained the Unix operating system line by line. When AT&T, which owned Unix, put an end to that with a new licence, he wrote a system of his own, small enough to teach, and called it MINIX, from mini-Unix.

Near the end he ran into a fault he couldn't find. MINIX would run for a quarter of an hour and then crash, apparently at random. He went as far as writing an imitation PC in software to catch it, but on that MINIX ran perfectly. He was about to give up when a student, Robbert van Renesse, mentioned that Intel's processor sends out a signal called interrupt 15 when it gets hot. The manual didn't say so. Tanenbaum added code to catch it, and within an hour his screen said: "Hi, I'm interrupt 15 - this is impossible, and you'll never see this message."

MINIX came out in 1987, with its complete source code printed in the back of Tanenbaum's textbook. Linus Torvalds bought a PC to run it, and went on to write Linux on that computer.

The version on this screen is from 2003. You can read its source code, or write a small program in C and run it.
