HiveWrite, a word processor written for this computer.

Try this:

 1. Open main.m, under Other Sources. Near the top is the list of
    styles: a name, a typeface, a size, and a colour: 0x, then red,
    green and blue from 00 to ff.
 2. Change the colour of "Title", for example 0x1f3a78 to 0xc02020,
    and choose Save in the File menu.
 3. Click the hammer. In the Project Build window click its hammer and
    wait for "Build succeeded".
 4. Quit HiveWrite if it is running. Click the screen, the fourth button
    of this window, and then the screen in the Launch window.
    Type a line and choose Title in the first menu of the toolbar.

Where things are:

 main.m      the window, the pages, the toolbar, files, printing
 panel.m     the WordArt window
 find.m      the Find and Replace window
 art.m       pictures and WordArt in the text
 wordart.c   the shapes, colours and styles of WordArt
 shape.c     lines and curves with smooth edges
 outline.c   the shapes of letters, read from the font files
 faces.m     the list of WordArt's typefaces
 kit.m       buttons, headings and menus

The finished HiveWrite in the Applications folder and in your home folder
is a separate copy. Nothing you change here can break it.
