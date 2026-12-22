---
title: Solaris CDE
subtitle: 2005 · SunOS / System V Unix
hero: /posters/solaris/desktop.webp
images:
  - src: /posters/solaris/desktop.webp
    alt: A dtterm window and the Common Desktop Environment Front Panel on Solaris
    caption: CDE’s Front Panel anchors the workspace beneath a dtterm terminal and the desktop’s textured backdrop.
---
## Origins

Solaris emerged when Sun Microsystems recast its BSD-derived SunOS workstation system around UNIX System V Release 4. The Solaris name encompassed the operating system, networking, and graphical environment; beneath it, SunOS 5 supplied the kernel and command-line foundation. The museum keeps the other half of that transition: the sunos414 tile runs the BSD-derived SunOS 4.1.4, the very line the SVR4 rewrite replaced. During the early 1990s, Sun workstations became characteristic tools of engineering, scientific visualization, electronic publishing, and the rapidly expanding internet. Their value lay not only in processor performance but in an integrated network culture built around NFS, remote shells, and mature Unix development tools.

The desktop visible here belongs to the Common Desktop Environment, or CDE. Announced through the Common Open Software Environment initiative in 1993 and released in 1994, CDE combined technologies contributed by Sun, Hewlett-Packard, IBM, and other Unix vendors. It wrapped the Motif toolkit and familiar Unix utilities in a shared visual language: a Front Panel for launching tools, virtual workspaces, File Manager, Style Manager, and the `dtterm` terminal. Solaris 2.6 shipped CDE alongside Sun’s earlier OpenWindows environment, helping make it the recognizable face of late-1990s commercial Unix.

## Significance

CDE represented an unusual ambition: consistency across competing workstation makers. A user moving between a Sun, an HP, or an IBM system could encounter related controls even when the underlying hardware and Unix variants differed. That promise mattered in laboratories and large organizations, where graphical applications often ran on one machine and displayed across the network on another. The desktop was less a sealed personal environment than an organized front end to shared computational infrastructure.

Its dense panels, small icons, and extensive configuration reflect expensive high-resolution displays and professional workflows. CDE did not conceal Unix. Terminal windows, mounted hosts, permissions, and process-oriented tools remained central, while drag-and-drop and session restoration made them approachable through a graphical workspace. This coexistence distinguishes the workstation tradition from the contemporary home PC.

## What you're looking at

This is Solaris 10, deliberately set up to run CDE. It was not the desktop Sun was steering people towards. Solaris 10 carried two: CDE, and the newer GNOME-based Java Desktop System. From the 11/06 update onwards, anyone logging in for the first time got the Java Desktop System by default instead of CDE. The museum overrides that default because CDE is the desktop this exhibit is about.

Solaris 10 dates from 2005, and it is the last Solaris that Sun Microsystems itself shipped — Oracle bought the company in 2010 — yet it preserves the mature CDE implementation and System V lineage. The copy running here is the final update, 1/13, which carries Oracle’s name.

The machine chosen to represent it is the **Sun Ultra 20**, an AMD Opteron workstation Sun announced in June 2005 with Solaris 10 preinstalled. It stands for the period and the processor family, not for the exact hardware underneath: the station emulates a generic x86 PC, not an Ultra 20 and not a SPARC. For Sun’s own processor, visit the SunOS 4.1.4 station, which emulates a SPARCstation 5.

## Legacy

Linux and commodity x86 systems eventually displaced much of the proprietary Unix workstation market, and desktop conventions shifted toward GNOME, KDE, and web applications. CDE nevertheless remained in long-lived industrial installations and was released as open-source software in 2012. Its deeper legacy is the networked workstation as a complete environment: graphical, programmable, multiuser, and comfortable treating another computer as a nearby resource. Modern remote development and cloud consoles inherit much of that assumption, even when their surfaces no longer resemble the Front Panel.
