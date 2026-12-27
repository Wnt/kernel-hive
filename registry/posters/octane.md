---
title: SGI Octane — IRIX 6.5
subtitle: 1997 · A workstation built around a crossbar
hero: /posters/octane/desktop.webp
images:
  - src: /posters/octane/desktop.webp
    alt: A plain blue-grey Indigo Magic Desktop, with the Toolchest at the upper left and seven icons with a green cube down the right edge
    caption: The desktop of the demos session at 1280 by 1024 pixels.
  - src: /posters/octane/intro.webp
    alt: The old Silicon Graphics cube of bent pipes turning in a window, with flames inside it and the word Octane above
    caption: SGI's introduction to the Octane, after the space bar.
  - src: /posters/octane/machine.webp
    alt: The SGI Octane, a blue-green cabinet, with its monitor, keyboard and mouse
    caption: The machine as it stands in the hall of this museum.
---
## Origins

Silicon Graphics introduced the Octane in January 1997 as the successor to the Indigo2. In most workstations of the day the processor, the memory, the disks and the graphics board took turns on one shared bus. The Octane has a crossbar instead, a switch that lets several pairs of them talk at the same time. The idea came from the company's big Origin servers.

## Significance

The Octane was a machine for people who worked in 3D all day: car and aircraft designers, film and television studios, surgeons and geologists looking at scans. This one has a MIPS R10000 processor at 195 MHz, 256 megabytes of memory and the SI graphics board with its texture option, which draws and shades triangles and wraps pictures around them in hardware.

## What you're looking at

The `demos` user is logged in to the Indigo Magic Desktop, on IRIX 6.5.30, the last release of SGI's Unix. The icons with a green cube come from SGI's own demonstration CD for the Octane, version 1.3: double-click one.

- **Octane_Intro** turns the Silicon Graphics cube. Move the pointer into its window and press the space bar for fire, sound and the Octane's name. Drag to turn it yourself; Esc leaves.
- **Egghead** rides a snowboard down a mountain, in a demo by Paradigm Simulation. Move the pointer into its window and press the space bar to set off; Esc leaves.
- **Engine_Model** is an engine with all its parts. Drag to turn it.
- **Head_Scan** draws a medical scan of a head as a solid block of data.
- **Aerial_Photo** moves, turns and zooms a photograph much larger than the window.
- **Terrain** flies over mountains once you click in its window.
- **Octane_Case** shows the Octane's own cabinet. Drag to turn it.

For a Unix shell, open the Toolchest at the upper left, choose Desktop, then Open Unix Shell, and try `hinv`, which lists the machine's hardware.

The keys go to the window under the pointer. The 3D demos run slower here than on the real machine, because its graphics board is worked out in software: the introduction and Egghead draw three or four pictures a second, Terrain about nine. Most of them take around twenty seconds to open.

## Legacy

SGI followed it with the Octane2 in 2000. By then graphics cards for ordinary PCs were catching up at a fraction of the price, and the company's MIPS workstations ended with the Fuel and the Tezro.
