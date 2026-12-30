# HiveCut

A multi-track video editor for Rhapsody DR2 on Intel, written for the `rhapsody` station. The clips
are the museum's own trailers at 480x272 and 272x480.

- Seven tracks: titles, two for pictures, four for sound. A project may name its
  tracks. A clip's picture and sound stay together until "Unlink Picture and Sound".
- The demo is the museum's trailer "Not This One", put together again from its parts: every shot a
  clip, the searcher's and the narrator's lines, the music and the sounds each on a track of their own.
- The window has any size from 740x640 up. The picture keeps its shape, the tracks get the rest.
- A click anywhere on the timeline moves the playhead there. Drag clips from the library,
  move and trim them on the timeline, split, copy, delete, close gaps. Up to 60 steps of undo.
- Layouts (whole picture, fill, halves, corners), dissolve and wipe, fades, opacity, volume, titles.
- "Make Movie..." writes a QuickTime movie: Cinepak at 480x272, 30 frames a second, and 16-bit
  stereo sound at 22050 Hz. The system's QuickTimePlayer opens it.

## Build

It is a ProjectBuilder project. In the guest, as root, in the folder with these files:

    sh tools/install.sh

compiles it as guest, puts `HiveCut.app` in `/Local/Applications` and in the home folder of the guest
account, and leaves the project in `/Local/Users/guest/HiveCut`. There a visitor opens `PB.project`,
changes the source, builds and runs it (`README.txt` has a first exercise). A full build takes about
7 seconds, one changed file about 5.

- `HiveCut.iconheader` is linked into the program: without that segment the Workspace refuses to start
  it ("not a valid program"). Its fields are separated by tabs: with spaces the program does not open.
- The files are dated 1 May 1998, before the clock at which the station starts. With newer dates make
  compiles everything each time, or does not see what a visitor changed.
- `Makefile.postamble` gives `-O2` and the header dependencies, which ProjectBuilder's makefiles lack.

## Clips

HiveCut reads `/Local/Movies`: `*.mov`, a `.peaks` file beside each (the drawn waveform) and
`Library.txt`, which names the parts shown in the library. Host tools, in `tools/`:

- `makemovie.c`: raw frames and sound to a movie of key frames only, so that every cut is exact.
- `makepeaks.c`: the `.peaks` files.
- `makedemo.py`: `Demo.hivecut`, the project that opens at start. `lines.json` has the place of every
  spoken line: in the trailer, and in `Searcher.mov` or `Narrator.mov`.
- `makeicon.py`: the program's icon, `HiveCut.tiff`. `makeicons.py`: the buttons' icons, `Icons.tiff`.

    cc -I. -o makemovie tools/makemovie.c movie.c cinepak.c -lm
    cc -I. -o makepeaks tools/makepeaks.c edit.c movie.c cinepak.c -lm

The movies are not in the repository. `install.sh` copies those in a folder `films/` beside this one to
`/Local/Movies`, with `Library.txt`.

Music: Bach, Prelude in C major, BWV 846, played by Kimiko Ishizaka (Open Well-Tempered Clavier, CC0).

## Measuring

With `HIVECUT_LOG=1` in the environment every playback writes to stderr: `PLAY` and the frame where it
begins, `STOP` and the frame where it ends, then frames played, frames drawn, sound buffers done. With
the window as large as the screen the station draws 1566 of 1570 frames, and the sound keeps time.

## Two traps of this AppKit

- A menu bar made in code gets its Apple menu from `-[NSApplication setAppleMenu:]`, which no header
  mentions. From a nib it comes by itself.
- A pressed button turns white and its text grey, like one out of use. `setHighlightsBy:
  NSPushInCellMask` leaves only the pushed-in edge. The buttons of the main window draw themselves
  (`ToolCell` in `controls.m`).
