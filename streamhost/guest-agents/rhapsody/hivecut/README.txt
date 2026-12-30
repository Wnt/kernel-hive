HiveCut, a video editor written for this computer.

Try this:

 1. Open timeline.m, under Classes. At the top is PICTURE_TRACK, the
    colour behind the video tracks.
 2. Double-click 0x7c8194, type 0xffb0c0 and choose Save in the File
    menu.
 3. Click the hammer. In the Project Build window click its hammer and
    wait for "Build succeeded". That takes a few seconds.
 4. Quit HiveCut if it is running. Click the screen, the fourth button
    of this window, and then the screen in the Launch window.
    The video tracks are now pink.

If the compiler finds a mistake, the Project Build window lists it. Click
the line there to go to the place in the code.

Where things are:

 timeline.m   the tracks and their names: drawing, dragging, trimming
 views.m      the picture and the clip library
 controls.m   the buttons, the headings, the counter
 player.m     sound, and pictures in time with it
 main.m       the window, the menus, saving, Make Movie
 edit.c       the project: clips, layouts, fades, mixing
 movie.c      reading and writing QuickTime movies
 cinepak.c    the video codec

The finished HiveCut in the Applications folder and in your home folder is
a separate copy. Nothing you change here can break it.
