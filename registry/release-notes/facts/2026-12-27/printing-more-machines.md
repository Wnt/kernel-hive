# printing: faster pages, and more machines that print — facts for release notes

**What changed:** a page from Windows 95 now lies in the printer's bin 13 s after
the visitor prints it; it took 35 s. Printing also works on new machines:

- **Rhapsody 5.1** (`rhapsody`): every program's Print panel, with the museum's
  HP Color LaserJet M477 already chosen.
- **Slackware 3.4** (`slackware`): xv prints its picture in colour with Ctrl-P, and
  `lpr` prints text and PostScript from a shell.
- **SuSE Linux 6.4** (`suse64`): Netscape prints with Alt-P, in colour.
- **NetBSD 1.4.1** (`netbsd14`): the text browser Lynx lists the printer under `p`.
- **PC-BSD** (`pcbsd`): every KDE program's print window has the printer chosen.
- **AIX 4.3.3** (`aix432`): Netscape prints IBM's home page of May 1998 in colour.
- **Tru64 UNIX 5.1B** (`tru64`): Netscape and `lpr` print.
- **OS/2 Warp 4.52** (`os2warp`): WebExplorer prints the Xerox home page of June 1998
  in colour. A small port program written for the museum carries the job.
- **SGI Indy R4400** (`indyr4400`): Netscape prints SGI's home page of May 2000 in colour.
- **BeOS R5** (`beos`): NetPositive prints BeBits in colour. BeOS could not print over a
  network, so the museum wrote it the missing part.
- **Windows for Workgroups 3.11** (`win311`): every program's Print command, in colour,
  through Microsoft's PostScript driver of 1993 and a small port program of the museum's own.

**Since:** 24 December 2026.

**What a visitor can do:** press Alt-P in OmniWeb on Rhapsody, then Return: the
Apple home page of 8 May 1998 comes out of the printer in colour.

**Why it was slow, and how it was fixed:** nothing slowed it down on purpose. A
page without colour waited 20 s for the three colours that would never come. The
rest was the cost of emulating the printer's own electronics: it now draws a page
in 3 s, before 10-13 s, and reads what Windows sends in 5-8 s, before 11-12 s.

**In the 3D hall:** sheets drawn from the bin and the piles on the table no longer
show through each other, and keep the order they were laid in.

**Long documents:** every sheet of a long job now reaches the hall; before, sheets in the
middle of a 16-page document stayed on the printer's own page only.

**Not claimed:** visitors in the hall without an account cannot print; their
copies of the machines are on a network of their own.
