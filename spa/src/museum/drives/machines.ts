// The drives of each type of machine, and what makes them its own: which recording, how fast the disk turns
// and the arm moves, and the case around it. The table in docs/lab/DRIVE-SOUNDS.md names the drives.
import type { DriveName } from '../../three/streamClient/drives';

/** What a case does to the sound inside it: it swallows what is above `lid` Hz, and its panels ring at `ring` Hz. */
export interface Box { lid: number; ring: number; level: number }
export interface Drive {
  kit: string;
  /** Milliseconds from one step of the head to the next; not given: as in the recording. */
  step?: number;
  /** Turns a minute of a hard disk. */
  rpm?: number;
  /** How fast a disc turns beside that of the recorded CD drive. */
  turn?: number;
  /** A CD drive that takes the disc through a slot or in a caddy. */
  trayless?: boolean;
  /** Milliseconds that the arm takes to the next track, and on average. */
  seek?: [near: number, average: number];
  /** How high its head sounds beside the recorded one: a heavy arm lower, a light one higher. */
  head?: number;
  /** Where the frame of the drive itself rings, Hz. */
  body?: number;
  /** Brings the recordings, which are not equally loud, nearer to each other. */
  level?: number;
  /** It stands beside the machine, not in its case. */
  apart?: boolean;
}
type Type = { stations: string; box: Box | null } & Partial<Record<DriveName, Drive>>;

/** The recorded drive is heard as it is. */
const OPEN = null;

const TYPES: Type[] = [
  // Commodore 1541
  { stations: 'c64 c64basic', box: OPEN,
    fd0: { kit: 'newtronics', level: 1.4 } },
  // Commodore 1541 with the VIC-20
  { stations: 'vic20', box: OPEN,
    fd0: { kit: 'newtronicsold', level: 0.93 } },
  // Commodore 1571
  { stations: 'c128', box: { lid: 11000, ring: 795, level: 0.95 },
    fd0: { kit: 'alps1541', step: 12, head: 1, body: 1810, level: 1.1 } },
  // Commodore 1551
  { stations: 'plus4', box: { lid: 11000, ring: 745, level: 0.95 },
    fd0: { kit: 'newtronicsold', head: 1, body: 1810, level: 0.75 } },
  // Commodore 8050
  { stations: 'cbm8032', box: { lid: 11000, ring: 420, level: 0.95 },
    fd0: { kit: 'bem525', step: 5, head: 1.22, body: 2600, level: 0.75 },
    fd1: { kit: 'bem525', step: 5, head: 1.16, body: 2990, level: 0.81 } },
  // Commodore 8250
  { stations: 'cbm2', box: { lid: 3800, ring: 345, level: 0.5 },
    fd0: { kit: 'ju475', step: 5, head: 0.82, body: 300, level: 1.4 },
    fd1: { kit: 'ju475', step: 5, head: 0.78, body: 340, level: 0.66 } },
  // Commodore 2040
  { stations: 'pet2001', box: { lid: 3800, ring: 280, level: 0.5 },
    fd0: { kit: 'sa400', step: 30, head: 0.82, body: 300, level: 1.7 },
    fd1: { kit: 'sa400', step: 30, head: 0.78, body: 340, level: 1.3 } },
  // Amiga 1000
  { stations: 'a1000', box: { lid: 5500, ring: 400, level: 0.6 },
    fd0: { kit: 'amiga', step: 3, head: 1, body: 300, level: 1.2 },
    fd1: { kit: 'amiga', step: 3, apart: true, head: 0.95, body: 340, level: 0.97 } },
  // Amiga 500
  { stations: 'amiga', box: { lid: 7500, ring: 385, level: 0.8 },
    fd0: { kit: 'amiga', step: 3, level: 0.81 },
    fd1: { kit: 'eib35', step: 3, apart: true, head: 0.82, body: 300, level: 0.95 } },
  // Amiga 3000
  { stations: 'a3000 amix', box: { lid: 5500, ring: 415, level: 0.6 },
    fd0: { kit: 'fdddosbox', step: 3, head: 1, body: 1810, level: 0.7 },
    hd: { kit: 'ps55', rpm: 3662, seek: [5, 19], head: 0.99, body: 3800, level: 0.66 } },
  // Amiga 4000
  { stations: 'amigaos35', box: { lid: 5500, ring: 340, level: 0.6 },
    fd0: { kit: 'mitsumid359', step: 3, head: 0.82, body: 300, level: 2.6 },
    hd: { kit: 'hdddosbox', rpm: 4500, seek: [4, 12], head: 0.94, body: 490, level: 0.99 } },
  // Apple Disk II
  { stations: 'apple2 apple2e', box: { lid: 11000, ring: 750, level: 0.95 },
    fd0: { kit: 'disk2', level: 0.6 },
    fd1: { kit: 'disk2', head: 0.95, level: 0.64 } },
  // Apple 3.5 Drive
  { stations: 'apple2gs', box: { lid: 11000, ring: 605, level: 0.95 },
    fd0: { kit: 'ju256', step: 6, head: 0.82, body: 300, level: 0.85 } },
  // Atari 1050
  { stations: 'atari800xl', box: OPEN,
    fd0: { kit: 'fd55', step: 20, head: 1.22, body: 880, level: 0.79 } },
  // Atari ST
  { stations: 'atarist', box: { lid: 7500, ring: 425, level: 0.8 },
    fd0: { kit: 'format35', step: 3, head: 0.82, body: 300, level: 0.86 } },
  // BBC Micro
  { stations: 'bbcmicro', box: { lid: 11000, ring: 410, level: 0.95 },
    fd0: { kit: 'bbc525', level: 1.1 } },
  // Acorn ARM Evaluation System
  { stations: 'armeval', box: { lid: 3800, ring: 410, level: 0.5 },
    fd0: { kit: 'bem525', step: 6, head: 0.82, body: 300, level: 1.6 } },
  // Acorn Archimedes
  { stations: 'riscos3', box: { lid: 5500, ring: 400, level: 0.6 },
    fd0: { kit: 'bem35', head: 1, body: 2600, level: 0.97 },
    hd: { kit: 'ps1', rpm: 3600, seek: [8, 28], head: 1.11, body: 1720, level: 1.5 } },
  // Amstrad CPC 6128
  { stations: 'amstradcpc', box: { lid: 7500, ring: 650, level: 0.8 },
    fd0: { kit: 'cpc3', level: 0.86 } },
  // Philips NMS 8250
  { stations: 'msx2 symbos', box: { lid: 5500, ring: 465, level: 0.6 },
    fd0: { kit: 'ju256', step: 3, head: 1, body: 2600, level: 1.1 } },
  // Spectravideo SVI-738
  { stations: 'svi738', box: { lid: 5800, ring: 540, level: 0.4 },
    fd0: { kit: 'eib35', step: 12, head: 1.22, body: 880, level: 1.2 } },
  // Panasonic FS-A1GT
  { stations: 'msxturbor', box: { lid: 7500, ring: 450, level: 0.8 },
    fd0: { kit: 'ju256', step: 6, head: 1.22, body: 880, level: 0.74 } },
  // SAM Coupe
  { stations: 'samcoupe', box: { lid: 7500, ring: 480, level: 0.8 },
    fd0: { kit: 'format35', step: 6, head: 1.22, body: 2600, level: 1 },
    fd1: { kit: 'format35', step: 6, head: 1.16, body: 2990, level: 0.83 } },
  // FM TOWNS
  { stations: 'fmtowns', box: { lid: 5000, ring: 425, level: 0.55 },
    fd0: { kit: 'teacfd235a', step: 3, head: 1, body: 1810, level: 0.95 },
    fd1: { kit: 'teacfd235a', step: 3, head: 0.95, body: 2080, level: 1.3 },
    cd: { kit: 'cdrom', turn: 0.75, trayless: true, head: 0.82, body: 300, level: 1.2 } },
  // Kaypro II
  { stations: 'cpm22', box: { lid: 11000, ring: 285, level: 0.95 },
    fd0: { kit: 'fd55', step: 6, head: 0.82, body: 300, level: 0.75 },
    fd1: { kit: 'fd55', step: 6, head: 0.78, body: 340, level: 0.76 } },
  // TRS-80 Model III
  { stations: 'trs80m3', box: { lid: 5000, ring: 240, level: 0.6 },
    fd0: { kit: 'sa400', step: 6, head: 1.22, body: 2600, level: 0.84 },
    fd1: { kit: 'sa400', step: 6, head: 1.16, body: 2990, level: 0.62 } },
  // IBM PC XT
  { stations: 'bootos msdoswin1 vision', box: { lid: 5500, ring: 290, level: 0.6 },
    fd0: { kit: 'ibm525', head: 1, body: 2600, level: 1.7 },
    hd: { kit: 'ps1', rpm: 3600, seek: [17, 85], head: 0.7, body: 350, level: 1.7 } },
  // Compaq Deskpro 386
  { stations: 'linux012 os213 xenix', box: { lid: 5500, ring: 385, level: 0.6 },
    fd0: { kit: 'ju475', step: 3, head: 1.22, body: 2600, level: 0.71 },
    hd: { kit: 'ps55', rpm: 3600, seek: [8, 29], head: 0.7, body: 350, level: 0.77 } },
  // IBM PS/2 Model 80
  { stations: 'ps2m80', box: { lid: 5000, ring: 205, level: 0.55 },
    fd0: { kit: 'alps', head: 1.22, body: 2600, level: 1.7 },
    hd: { kit: 'ps1', rpm: 3600, seek: [8, 30], head: 0.88, body: 3800, level: 1.2 } },
  // IBM PS/2 Model 77
  { stations: 'os2warp', box: { lid: 5500, ring: 330, level: 0.6 },
    fd0: { kit: 'ps1fd35', head: 0.82, body: 300, level: 0.52 },
    hd: { kit: 'hdddosbox', rpm: 4316, seek: [2.5, 13], head: 0.85, body: 2700, level: 0.62 } },
  // IBM PS/ValuePoint
  { stations: 'freedos minix2 pcgeos win311', box: { lid: 5500, ring: 350, level: 0.6 },
    fd0: { kit: 'teacfd235c', step: 3, head: 0.82, body: 300, level: 2.6 },
    fd1: { kit: 'fd55', step: 3, head: 1, body: 2600, level: 0.79 },
    hd: { kit: 'ps55', rpm: 3600, seek: [4, 15], head: 1.4, body: 1150, level: 0.92 } },
  // Compaq Deskpro 2000
  { stations: 'nt351 palmpc', box: { lid: 5500, ring: 305, level: 0.6 },
    fd0: { kit: 'mitsumid359', step: 3, head: 1.22, body: 2600, level: 1.7 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [2, 11], head: 0.83, body: 3800, level: 0.92 } },
  // Gateway 2000
  { stations: 'magiccap slackware tinycore win95', box: { lid: 5000, ring: 320, level: 0.55 },
    fd0: { kit: 'samsungsfd321', step: 3, head: 1.22, body: 2600, level: 4.6 },
    hd: { kit: 'hdddosbox', rpm: 4500, seek: [3, 11], head: 1.15, body: 3800, level: 0.64 },
    cd: { kit: 'cdrom', turn: 0.95, head: 0.89, body: 2030, level: 0.9 } },
  // BeBox
  { stations: 'bebox', box: { lid: 5000, ring: 325, level: 0.55 },
    fd0: { kit: 'eib35', step: 3, head: 1, body: 2600, level: 0.9 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [3, 12], head: 0.7, body: 350, level: 1.2 },
    cd: { kit: 'cdrom', turn: 1, head: 0.9, body: 490, level: 1.1 } },
  // Hitachi Flora Prius 330J
  { stations: 'beos', box: { lid: 5000, ring: 310, level: 0.55 },
    fd0: { kit: 'mitsumid359', step: 3, head: 1.15, body: 2600, level: 1.7 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [2, 11], head: 0.9, body: 2050, level: 1 },
    cd: { kit: 'cdrom', turn: 1.25, head: 1.05, body: 1340, level: 0.95 } },
  // IBM PC 300PL
  { stations: 'netbsd14 nt4 oberon', box: { lid: 5500, ring: 295, level: 0.6 },
    fd0: { kit: 'alps', head: 0.82, body: 300, level: 1.7 },
    hd: { kit: 'deskstar', rpm: 7200, seek: [2.2, 9], head: 0.7, body: 350, level: 1.1 },
    cd: { kit: 'cdrom', turn: 1.3, head: 1.08, body: 1340, level: 1 } },
  // Dell Dimension XPS T500
  { stations: 'debian22 redhat62 rhapsody suse64', box: { lid: 5500, ring: 300, level: 0.6 },
    fd0: { kit: 'necfd1231a', step: 3, head: 1.22, body: 2600, level: 1.6 },
    hd: { kit: 'toshibahdwr', rpm: 7200, seek: [2, 9], head: 0.75, body: 910, level: 1.6 },
    cd: { kit: 'cdrom', turn: 1.38, head: 1.15, body: 420, level: 1.2 } },
  // Compaq Presario 5000
  { stations: 'win98se', box: { lid: 5500, ring: 345, level: 0.6 },
    fd0: { kit: 'samsungsfd321', step: 3, head: 0.82, body: 300, level: 5 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [2, 9.5], head: 1.18, body: 2090, level: 0.7 },
    cd: { kit: 'cdrom', turn: 1.32, head: 1.1, body: 330, level: 1.2 } },
  // Compaq Deskpro EN
  { stations: 'chokanji reactos', box: { lid: 6000, ring: 510, level: 0.65 },
    fd0: { kit: 'necfd1231b', step: 3, head: 1, body: 1270, level: 3.1 },
    hd: { kit: 'deskstar', rpm: 7200, seek: [1.2, 8.9], head: 0.94, body: 490, level: 0.97 },
    cd: { kit: 'cdrom', turn: 1.35, head: 1.11, body: 750, level: 0.78 } },
  // Silicon Graphics 540
  { stations: 'win2000', box: { lid: 6000, ring: 260, level: 0.6 },
    fd0: { kit: 'necfd1231b', step: 3, head: 1, body: 1270, level: 3.1 },
    hd: { kit: 'deskstar', rpm: 7200, seek: [1.2, 8.9], head: 0.9, body: 620, level: 0.95 },
    cd: { kit: 'cdrom', turn: 1.35, head: 1.11, body: 750, level: 0.78 } },
  // Dell Dimension 8100
  { stations: 'aros freebsd411 helenos kolibrios ubuntu winxp', box: { lid: 5000, ring: 285, level: 0.55 },
    fd0: { kit: 'necfd1231c', step: 3, head: 1, body: 1810, level: 2.2 },
    hd: { kit: 'toshibahdwr', rpm: 7200, seek: [1.5, 9], head: 0.7, body: 350, level: 1 },
    cd: { kit: 'cdrom', turn: 1.45, head: 1.22, body: 1230, level: 0.99 } },
  // HP Compaq dc5800
  { stations: 'alpine pcbsd redstar2 redstar3 templeos toaruos', box: { lid: 6000, ring: 360, level: 0.65 },
    hd: { kit: 'toshibahdwr', rpm: 7200, seek: [1, 8.5], head: 0.8, body: 2360, level: 1.4 },
    cd: { kit: 'cdrom', turn: 1.42, head: 1.2, body: 540, level: 1 } },
  // Siemens SIMATIC Microbox PC
  { stations: 'qnx', box: { lid: 5800, ring: 1100, level: 0.4 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [2, 12], head: 0.76, body: 1150, level: 0.66 } },
  // Compaq ProLiant DL380
  { stations: 'proliant380', box: { lid: 6500, ring: 195, level: 0.6 },
    fd0: { kit: 'teacfd235c', step: 3, head: 1.22, body: 2600, level: 2 },
    hd: { kit: 'toshibahdwr', rpm: 10000, seek: [0.6, 5.2], head: 1.22, body: 3800, level: 1.6 },
    cd: { kit: 'cdrom', turn: 1.12, head: 0.94, body: 630, level: 0.94 } },
  // IBM RS/6000 S80
  { stations: 'aix432', box: { lid: 5500, ring: 295, level: 0.6 },
    fd0: { kit: 'necfd1231a', step: 3, head: 0.82, body: 300, level: 1.8 },
    hd: { kit: 'toshibahdwr', rpm: 10000, seek: [0.6, 5.4], head: 1.18, body: 2820, level: 1.3 },
    cd: { kit: 'cdrom', turn: 0.82, head: 0.85, body: 1580, level: 0.78 } },
  // Workgroup Server 95 and Macintosh Quadra 800
  { stations: 'aux macos753', box: { lid: 5000, ring: 405, level: 0.55 },
    hd: { kit: 'hdddosbox', rpm: 4500, seek: [3, 12], head: 1.04, body: 1370, level: 0.86 },
    cd: { kit: 'cdrom', turn: 0.85, trayless: true, head: 0.86, body: 380, level: 1.1 } },
  // Power Macintosh 9500
  { stations: 'copland', box: { lid: 5000, ring: 330, level: 0.55 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [2, 10], head: 1.1, body: 1200, level: 0.8 },
    cd: { kit: 'cdrom', turn: 0.9, head: 0.88, body: 520, level: 1 } },
  // Power Macintosh G3 All-in-One
  { stations: 'g3aio', box: { lid: 5000, ring: 270, level: 0.6 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [2, 9.5], head: 1.4, body: 1550, level: 0.7 },
    cd: { kit: 'cdrom', turn: 1.18, head: 0.99, body: 810, level: 0.79 } },
  // Power Mac G4
  { stations: 'macos9 macosx', box: { lid: 5000, ring: 300, level: 0.55 },
    hd: { kit: 'deskstar', rpm: 7200, seek: [2, 9], head: 0.77, body: 970, level: 1.1 },
    cd: { kit: 'cdrom', turn: 1.24, head: 1.03, body: 1040, level: 0.93 } },
  // Power Mac G4 Cube
  { stations: 'g4cube', box: { lid: 5800, ring: 1100, level: 0.4 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [2, 9.5], head: 1.28, body: 470, level: 1.1 },
    cd: { kit: 'cdrom', turn: 1.15, trayless: true, head: 0.96, body: 1450, level: 1.1 } },
  // Power Mac G5
  { stations: 'g5', box: { lid: 3800, ring: 245, level: 0.5 },
    hd: { kit: 'toshibahdwr', rpm: 7200, seek: [1, 8.5], head: 0.86, body: 440, level: 1 },
    cd: { kit: 'cdrom', turn: 1.4, head: 1.17, body: 960, level: 0.99 } },
  // Xserve
  { stations: 'xserve xserve2008', box: { lid: 6500, ring: 150, level: 0.6 },
    hd: { kit: 'toshibahdwr', rpm: 7200, seek: [1, 8.5], head: 1.06, body: 560, level: 0.96 },
    cd: { kit: 'cdrom', turn: 1.16, head: 0.97, body: 350, level: 1.3 } },
  // NeXTcube
  { stations: 'nextstep', box: { lid: 6000, ring: 400, level: 0.65 },
    hd: { kit: 'hdddosbox', rpm: 4412, seek: [2.5, 14], head: 0.7, body: 350, level: 0.94 } },
  // Sony NEWS
  { stations: 'newsos', box: { lid: 6000, ring: 580, level: 0.65 },
    fd0: { kit: 'ps1fd35', step: 3, head: 1.22, body: 2600, level: 0.44 },
    hd: { kit: 'hdddosbox', rpm: 4412, seek: [2.5, 14], head: 0.77, body: 970, level: 0.73 } },
  // SGI Indy
  { stations: 'indyr4400 irix', box: { lid: 6000, ring: 400, level: 0.65 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [2, 10.5], head: 0.91, body: 860, level: 0.63 } },
  // SGI Indigo2
  { stations: 'indigo2', box: { lid: 5500, ring: 270, level: 0.6 },
    hd: { kit: 'hdddosbox', rpm: 5400, seek: [2.5, 11], head: 1.1, body: 2050, level: 0.67 } },
  // SGI O2
  { stations: 'o2', box: { lid: 5500, ring: 700, level: 0.6 },
    hd: { kit: 'deskstar', rpm: 7200, seek: [1, 9], head: 0.85, body: 2700, level: 0.85 },
    cd: { kit: 'cdrom', turn: 1.02, head: 0.91, body: 1130, level: 0.81 } },
  // SGI Octane
  { stations: 'octane', box: { lid: 3800, ring: 340, level: 0.5 },
    hd: { kit: 'deskstar', rpm: 7200, seek: [1, 8.5], head: 1.04, body: 1370, level: 1.5 } },
  // SGI Fuel
  { stations: 'fuel', box: { lid: 5000, ring: 245, level: 0.55 },
    hd: { kit: 'toshibahdwr', rpm: 10000, seek: [0.6, 5], head: 1.31, body: 720, level: 0.8 },
    cd: { kit: 'cdrom', turn: 1.28, head: 1.06, body: 580, level: 1 } },
  // SPARCstation 5
  { stations: 'sunos414', box: { lid: 6000, ring: 340, level: 0.65 },
    hd: { kit: 'wd102aa', rpm: 5400, seek: [2, 10], head: 1.08, body: 640, level: 0.91 },
    cd: { kit: 'cdrom', turn: 0.8, head: 0.83, body: 690, level: 0.67 } },
  // Sun Ultra 20
  { stations: 'solaris', box: { lid: 5500, ring: 295, level: 0.6 },
    hd: { kit: 'toshibahdwr', rpm: 7200, seek: [1, 8.5], head: 0.92, body: 1150, level: 1.5 },
    cd: { kit: 'cdrom', turn: 1.41, head: 1.18, body: 2200, level: 0.74 } },
  // Sun Ultra 45
  { stations: 'ultra45', box: { lid: 5000, ring: 220, level: 0.55 },
    hd: { kit: 'toshibahdwr', rpm: 7200, seek: [1, 8.5], head: 0.99, body: 2990, level: 1.5 },
    cd: { kit: 'cdrom', turn: 1.36, trayless: true, head: 1.13, body: 1720, level: 1 } },
  // Sun Ultra 40
  { stations: 'ultra40', box: { lid: 5000, ring: 215, level: 0.6 },
    hd: { kit: 'toshibahdwr', rpm: 7200, seek: [1, 8.5], head: 1.03, body: 2750, level: 1.5 },
    cd: { kit: 'cdrom', turn: 1.36, trayless: true, head: 1.1, body: 1800, level: 1 } },
  // Sun Ultra 80
  { stations: 'ultra80', box: { lid: 3800, ring: 210, level: 0.5 },
    hd: { kit: 'toshibahdwr', rpm: 10000, seek: [0.6, 5.5], head: 1.14, body: 1460, level: 1.8 } },
  // Sun Blade 1000
  { stations: 'blade1000', box: { lid: 3800, ring: 210, level: 0.5 },
    hd: { kit: 'deskstar', rpm: 10000, seek: [0.6, 5.5], head: 1.15, body: 3800, level: 1.3 },
    cd: { kit: 'cdrom', turn: 1.22, head: 1.02, body: 450, level: 1.4 } },
  // Sun Fire V120
  { stations: 'v120', box: { lid: 6500, ring: 260, level: 0.6 },
    hd: { kit: 'deskstar', rpm: 10000, seek: [0.4, 4.7], head: 1.4, body: 1920, level: 1.1 },
    cd: { kit: 'cdrom', turn: 1.1, head: 0.93, body: 2600, level: 0.94 } },
  // HP B160L
  { stations: 'hpuxvue', box: { lid: 5500, ring: 280, level: 0.6 },
    hd: { kit: 'hdddosbox', rpm: 5400, seek: [2, 10], head: 1.27, body: 690, level: 1.1 },
    cd: { kit: 'cdrom', turn: 0.92, head: 0.87, body: 880, level: 0.79 } },
  // HP workstation c3700
  { stations: 'c3700', box: { lid: 5000, ring: 255, level: 0.55 },
    hd: { kit: 'deskstar', rpm: 10000, seek: [0.6, 4.9], head: 1.27, body: 690, level: 1.4 },
    cd: { kit: 'cdrom', turn: 1.25, head: 1.05, body: 2390, level: 0.89 } },
  // HP Workstation zx6000
  { stations: 'win2008', box: { lid: 6000, ring: 200, level: 0.6 },
    hd: { kit: 'toshibahdwr', rpm: 15000, seek: [0.4, 3.8], head: 1.35, body: 2350, level: 1.6 },
    cd: { kit: 'cdrom', turn: 1.12, head: 0.95, body: 760, level: 0.9 } },
  // AlphaServer GS320
  { stations: 'tru64', box: { lid: 6500, ring: 110, level: 0.6 },
    hd: { kit: 'hdddosbox', rpm: 7200, seek: [1, 8], head: 1.4, body: 1920, level: 0.9 },
    cd: { kit: 'cdrom', turn: 1.2, head: 1, body: 1870, level: 0.77 } },
  // AlphaServer ES40
  { stations: 'w2kalpha', box: { lid: 6500, ring: 140, level: 0.6 },
    hd: { kit: 'hdddosbox', rpm: 7200, seek: [1, 8], head: 1.4, body: 1920, level: 0.9 },
    cd: { kit: 'cdrom', turn: 1.2, head: 1, body: 1870, level: 0.77 } },
  // IBM System p5 550Q
  { stations: 'p5550q', box: { lid: 6500, ring: 150, level: 0.6 },
    hd: { kit: 'toshibahdwr', rpm: 10000, seek: [0.4, 4.7], head: 1.4, body: 1860, level: 1.6 } },
  // Apollo workstation
  { stations: 'domainos', box: { lid: 5500, ring: 340, level: 0.6 },
    hd: { kit: 'ps1', rpm: 3600, seek: [5, 18], head: 1.4, body: 780, level: 1.8 } },
];

export interface Heard extends Drive { box: Box | null }

/** By station and drive. A machine that is not here is silent: it has no moving disk, or no recording fits it. */
export const DRIVES_OF: Record<string, Partial<Record<DriveName, Heard>>> = {};
for (const { stations, box, ...drives } of TYPES) {
  const heard = Object.fromEntries(Object.entries(drives).map(([name, drive]) => [name, { ...drive, box: drive.apart ? null : box }]));
  for (const station of stations.split(' ')) DRIVES_OF[station] = heard;
}
