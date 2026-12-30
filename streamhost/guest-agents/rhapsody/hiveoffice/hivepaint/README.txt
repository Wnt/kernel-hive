HivePaint, a paint program written for this computer.

Try this:

 1. Open main.m, under Other Sources. Near the top is the list of
    colours: 0x, then red, green and blue from 00 to ff.
 2. Change one of them, for example 0xe02020 to 0xff00ff, and choose
    Save in the File menu.
 3. Click the hammer. In the Project Build window click its hammer and
    wait for "Build succeeded".
 4. Quit HivePaint if it is running. Click the screen, the fourth button
    of this window, and then the screen in the Launch window.
    Your colour is in the row at the bottom.

Where things are:

 main.m      the window, the menus, files, printing
 canvas.m    the tools: what the mouse does on the picture
 paint.c     the pixels: filling, turning, resizing, effects, figures
 shape.c     lines and curves with smooth edges
 outline.c   the shapes of letters, read from the font files
 faces.m     the list of typefaces
 kit.m       buttons, headings and menus

The finished HivePaint in the Applications folder and in your home folder
is a separate copy. Nothing you change here can break it.
