---
title: Compaq ProLiant DL380
subtitle: 2000 · Compaq · Windows 2000 Server with Active Directory
hero: /posters/proliant380/desktop.webp
images:
  - src: /posters/proliant380/desktop.webp
    alt: The console Active Directory Users and Computers, with the departments of Aldermoor Instruments in a tree on the left and in a list on the right.
    caption: Active Directory Users and Computers. The folder People holds the staff of an invented company, department by department.
  - src: /posters/proliant380/new-user.webp
    alt: The properties of a user account just made in the Visitors folder.
    caption: Vera Visitor has just got an account in the folder Visitors. This is the work an administrator did when somebody started on Monday.
---
## Origins

The ProLiant DL380 was Compaq's server for the office: 13 centimetres high, made to be screwed into a rack, with one or two Pentium III processors and drives that could be changed while it ran. Compaq sold this first model from the end of 1999 until 2001. HP bought Compaq in 2002 and kept the name, and a ProLiant DL380 is still made today.

Windows 2000 Server came out in February 2000. Its great novelty was **Active Directory**. Before it, a Windows network kept its users in a plain list, and a large company had many such lists. Active Directory put people, computers, printers and groups into one tree, which could be arranged like the company itself.

## Significance

When somebody signed in to an office computer in the 2000s, a server like this one in a locked room decided whether they could. It is called a domain controller. It checked the password, and it knew which folders and printers that person might use. Most office workers used Active Directory every morning and never heard its name. Its descendants still do the same work.

## What you're looking at

You sit at the server itself, signed in as the administrator of **Aldermoor Instruments**, a company that we invented, with 67 people, their groups and their computers.

- **Look around.** Open the departments under *People*. Double-click somebody to see their room, their telephone number and, under *Organization*, their manager.
- **Make yourself an account.** Right-click *Visitors*, choose *New* and then *User*, type a name and a logon name, and click *Next* until you are done.
- **Change something.** Right-click a user to reset the password, disable the account or move the person to another department.
- **Close the console** and the desktop is behind it: the company's files, the event log and the performance monitor.

You cannot break anything for long: when the machine is reset, the directory is as it was, and your account is gone.

The museum does not emulate the DL380 itself. The computer that runs here is an ordinary PC with a Pentium III, made by the emulator QEMU, without Compaq's drive controller or its management chips. Windows and its directory are the real ones. The machine is not connected to any network, so nobody can sign in to it from another computer. Its calendar always starts on 16 March 2001.

## Legacy

Windows NT 4.0 Workstation and Windows 2000 stand elsewhere in the museum. They are the kind of computers that signed in to a server like this.
