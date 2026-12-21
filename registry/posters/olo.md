---
title: Olo 2026.12.20
subtitle: 2026 · a Linux desktop in the spirit of BeOS
hero: /posters/olo/desktop.webp
images:
  - src: /posters/olo/desktop.webp
    alt: The Olo desktop at 1280×800 over the Dunes wallpaper — blue dunes under a pale sky with a sunrise glow at the left edge. Deskbar sits in the top-right corner with the Olo ring logo, the date and clock, a row of tray icons, "Workspace 1" and entries for Browser and Terminal; Tracker's desktop icons for the disk olo, Home and the Trash run down the right side. Behind, an Olo Browser window shows a blue AltaVista heading and a search box at http://search.retronet/; in front, a Terminal window whose yellow tab reads olo@olo:~ waits at the prompt [olo@olo ~]$
    caption: Olo 2026.12.20 logged in as olo — Deskbar in the corner where BeOS put it, the yellow tab on the active window and a grey one on the window behind it, menu bars inside the windows rather than across the screen. Olo Browser has the museum's own 1990s web open; the Terminal has the keyboard. This is the exact frame the exhibit restores to.
---
## Origins

BeOS was Be Inc.'s 1990s answer to the question of what a personal computer's desktop should feel like when nothing is allowed to make it wait. Be did not survive as a company, and since 2001 the Haiku project — which this hall also runs, beside the BeOS R5 original — has kept that system alive by rebuilding it interface for interface, so that BeOS programs still run.

Olo takes the other road. It contains no BeOS code and runs no BeOS programs. It is a desktop for Linux, written in Rust from the window server up, that rebuilds the *shape* of BeOS: a yellow tab on the active window, **Deskbar** in the top-right corner, **Tracker** owning both the desktop and every folder window, a menu bar inside each window rather than across the top of the screen. Its own manual calls it "a Linux desktop in the spirit of BeOS" and signs off "with warm thanks to BeOS, and to the manuals that once came in the box".

It is developed in the open on GitHub (`benmyles/olo`) under the MIT licence. Until October 2026 it was called **Tabula**. Release 2026.12.20, the build on this screen, came out on 20 December 2026; it is beta, and installs on top of Fedora 44 or 45 on x86-64. Olo is not a distribution: you install Fedora, run Olo's installer, and log out of GNOME into **Olo Desktop** — or, as here, put it on a Fedora with no desktop at all and let Olo's own login screen be the only one.

## Significance

The homage runs deeper than the colour of a tab. The window server is called **app_server**, as BeOS's was, and is built on Olo's own fork of the Smithay compositor library. The renderer and the Wayland client underneath every app began as code from the Zed editor's GPUI and are now Olo's own. **DeskCalc** is BeOS's desk calculator; **StyledEdit**, like BeOS's, keeps a document's styles in the file's extended attributes so the text itself stays plain. The mouse pointer is Haiku's own cursor set. Among the five looks in Preferences are one with BeOS R5's palette and icons, one after Mac OS 9's Platinum, one after the AmigaOS Workbench 3 and one after early Mac OS X Aqua.

What makes it a 2026 system rather than a costume is everything around that. There are 24 native apps on one shared Rust kit — mail, calendar, passwords, a phone client over Bluetooth, and since 17 December an **Olo Browser** built on the Ladybird engine, the browser that grew out of SerenityOS, another of this hall's exhibits. The design rule is BeOS's responsiveness restated for 2026: nothing polls in the background and nothing redraws when the screen has not changed, measured against an 8.3-millisecond frame at 120 Hz. Upgrades replace the running desktop in place while your windows stay open and your shells keep running.

And it is built for a reader BeOS never imagined. **Olo Agent Armada** runs persistent trees of Claude Code, Codex, Antigravity and Pi coding agents, locally or on remote hosts; **Agent Screens** give each agent an Olo desktop of its own to drive; every Olo window exposes a tree of named controls an agent can read and click by name instead of guessing from pixels. The manual has a chapter for it, called "Two Readers". Few desktops in this hall were designed with a second, non-human user in mind; this one says so on the box.

## What you're looking at

An x86-64 PC with 4 cores and 4 GB of memory running Fedora 45, with Olo 2026.12.20 installed by upstream's own installer in its headless mode. The account is `olo`. The display is 1280×800 with Olo's default Dunes wallpaper, Olo Browser open on the museum's own web, and a Terminal window in front with the keyboard.

The keyboard is in Olo's default **Mac** profile: ⌘ is the Super (Windows) key, and Control does the window work. ⌘Space opens the command palette — type `trac` and Return for Tracker. ⌘Tab switches applications, ⌃↑ shows every window at once, and double-clicking a yellow tab rolls its window up to the tab alone. Browser opens from Deskbar or the command palette; this machine has no route to the internet, but it can reach the hall's own 1990s web at `http://search.retronet/`.

Be honest with it about the hardware. Upstream says Olo needs a 3D-capable GPU and develops it mainly on one laptop, a Lenovo ThinkPad P1 Gen 9. This machine has **no GPU at all**. The compositor runs on the software path Olo's developers use for testing — llvmpipe composes the screen and lavapipe draws the apps, all on the CPU — so expect it to feel slower than Olo is meant to. Everything you see is real Olo; how fast it moves is not a verdict on it.

## Legacy

Too new to have one. What this exhibit records is a direction of travel. Haiku kept BeOS alive by being compatible with it; Olo keeps it alive by being influenced by it, the way later desktops carried the Macintosh's menu bar or the Alto's windows without carrying their code. Twenty-five years after Be closed, someone thought its desktop worth rebuilding from nothing on a modern kernel — and then added the tools for the kind of work people do on a computer in 2026.

Walk from the BeOS R5 station to Haiku to here, and the yellow tab is the same yellow. Everything underneath it has changed.
