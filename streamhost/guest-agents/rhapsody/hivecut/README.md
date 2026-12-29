# HiveCut

A multi-track video editor for Rhapsody DR2 on Intel, written for the `rhapsody` station. The clips
are the museum's own trailers at 480x272 and 272x480.

- Six tracks: titles, two for pictures, three for sound. A clip's picture and sound stay together
  until "Unlink Picture and Sound".
- Drag clips from the library, move and trim them on the timeline, split, copy, delete, close gaps.
  Up to 60 steps of undo.
- Layouts (whole picture, fill, halves, corners), dissolve and wipe, fades, opacity, volume, titles.
- "Make Movie..." writes a QuickTime movie: Cinepak at 480x272, 30 frames a second, and 16-bit
  stereo sound at 22050 Hz. The system's QuickTimePlayer opens it.

## Build

In the guest, as root:

    make install

This puts `HiveCut.app` in `/Local/Applications`. `HiveCut.iconheader` is linked into the program:
without that segment the Workspace refuses to start it ("not a valid program"), and it remembers the
refusal until the next login. For visitors, put a copy in the home folder of the guest account.

## Clips

HiveCut reads `/Local/Movies`: `*.mov`, a `.peaks` file beside each (the drawn waveform) and
`Library.txt`, which names the parts shown in the library. Host tools:

- `makemovie.c`: raw frames and sound to a movie of key frames only, so that every cut is exact.
- `makepeaks.c`: the `.peaks` files.
- `makedemo.py`: `Demo.hivecut`, the project that opens at start.
- `makeicon.py`: the icon, `HiveCut.tiff`.

    cc -o makemovie makemovie.c movie.c cinepak.c -lm
    cc -o makepeaks makepeaks.c edit.c movie.c cinepak.c -lm

The movies are not in the repository.

Music: Bach, Prelude in C major, BWV 846, played by Kimiko Ishizaka (Open Well-Tempered Clavier, CC0).

## Measuring

With `HIVECUT_LOG=1` in the environment every playback ends with a line on stderr: frames played,
frames drawn, sound buffers done.
