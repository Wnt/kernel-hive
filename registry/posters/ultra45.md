---
title: Sun Ultra 45
subtitle: 2006 · Sun Microsystems · Solaris 10 and the Java Desktop System
hero: /posters/ultra45/screen.webp
images:
  - src: /posters/ultra45/screen.webp
    alt: The Java Desktop System of Solaris 10 in blue, with a column of icons, a Mozilla window with a start page and a terminal with a list of processes.
    caption: The desktop as you find it. The page in Mozilla is stored on the machine and lists what to try.
  - src: /posters/ultra45/staroffice.webp
    alt: A StarOffice 7 text document with three typed lines, under rows of toolbar buttons, on the blue Solaris desktop.
    caption: StarOffice 7 with a few lines typed into a new document. The icon on the desktop opens it.
  - src: /posters/ultra45/java2d.webp
    alt: The Java 2D Demo window with rows of Duke, the Java mascot, in fading colours, squares that show how colours mix, and a moving figure.
    caption: The Composite page of the Java 2D Demo. Duke, the mascot of Java, fades from one step to the next.
---
## Origins

For twenty years a Sun workstation had meant a processor of Sun's own design, SPARC. In February 2006 the company brought out two more of them, the small Ultra 25 and this one, the Ultra 45, with one or two UltraSPARC IIIi processors at 1.6 GHz and up to 16 GB of memory. They were the last. The same price list already had Sun workstations with AMD processors, which ran Windows and Linux as well.

## Significance

The Ultra 45 was for people whose programs existed only for SPARC, in chip design and engineering above all, and who could not simply move.

The system outlived the machine. **Solaris 10** of 2005 let an administrator watch a running computer in detail with DTrace and divide one computer into many with zones. The version of June 2006 that you see here was the first with **ZFS**, a file system that notices when a disk returns wrong data. Sun published most of the source code, and ZFS is in use on other systems to this day.

## What you're looking at

This is not the CDE desktop of the Sun Fire V120 and the Ultra 80 in this museum. Sun had moved to **GNOME**, the desktop of many Linux systems, and called its version the **Java Desktop System**. Most of it has nothing to do with Java, but Java was the name everybody knew.

- **Mozilla 1.7** shows a start page. The links under *Java applets* open small programs inside the browser, as web pages did then.
- **System activity** is `prstat`, the list of processes, with the busiest at the top. Start something and watch it climb.
- **StarOffice 7** is Sun's own office suite. The icon opens an empty text document after a minute or two, and *File*, *New* has the spreadsheet and the drawing program. Sun gave most of its source code away in 2000 as OpenOffice.org, and LibreOffice of today descends from that.
- **Java 2D Demo** and **SwingSet2** on the desktop are Sun's own showcases for Java. Double-click one and give it a minute.
- **GIMP**, **jEdit** and a calendar are there too, and **Terminal** gives you a root shell. Try `uname -a` or `psrinfo -v`.

You are root, the all-powerful user, and you may break anything. A reset brings everything back. There is no way out to the internet.

One thing is not as the label says. The emulator does not know the Ultra 45. It imitates the **Sun Ultra 5/10** of 1998, with one UltraSPARC-IIi processor at 360 MHz and 768 MB of memory, and that is what Solaris reports. The real machine was many times faster. The operating system and the programs are the real ones.

## Legacy

Sun stopped selling the Ultra 45 in 2008 and made no SPARC workstation after it. Oracle bought the company in 2010. SPARC went on in servers for some years more, and Solaris is still maintained.
