import type { EnrichedVM, PosterDoc } from '../types';
import type { Tour } from './hall/tour';

/** What the page says about a machine that has no station: one looks at it,
 *  reads about it and takes it apart, but no system runs on it here. */
interface Exhibit {
  /** For the card beside it. */
  short: string;
  facts: [string, string][];
  story: string[];
  /** For the card, when the year is not known well: the one in exhibits.json then only gives its place. */
  dated?: string;
}

export const EXHIBITS: Record<string, Exhibit> = {
  crayxmp: {
    short: 'Four processors standing in a ring, with a padded bench over their power supplies.',
    facts: [
      ['Year', '1984; the first X-MP came out in 1982'],
      ['Maker', 'Cray Research'],
      ['Processors', 'Four vector processors at 105 MHz (9.5 ns)'],
      ['Memory', '8 million words of 64 bits, 64 MB'],
      ['Peak speed', 'Over 800 million floating-point operations a second'],
      ['Price', 'About 15 million dollars in 1984, without disks'],
      ['Systems', 'COS, later UNICOS, a Unix'],
    ],
    story: [
      'The Cray-1 of 1975 was one very fast processor. For its successor Steve Chen, the principal designer, put several of them around one shared memory, first two and then four. The X-MP was the fastest computer in the world from 1983 to 1985, when the Cray-2 took its place.',
      'The shape is there for the wiring. Columns that stand in an arc keep the wires between them short, and in 9.5 billionths of a second a signal does not get far. The bench around the foot is the power supply, with cushions on top.',
      'Physicists and engineers did most of the queueing for a machine like this, but not all of it. The short film The Adventures of André & Wally B. was largely rendered on an X-MP/48, and the computer graphics of The Last Starfighter on an X-MP too, both in 1984.',
      'This one is modelled after the X-MP/48 that was used at CERN and later stood in the corridors of the EPFL in Lausanne. One column and one power supply are under clear covers, as they were there. Only the mainframe is here: a complete system also had cabinets for its disks and its solid-state storage, and its cooling machinery in another room.',
    ],
  },
  reader_ibm711: {
    short: 'The operator’s card reader: 250 punched cards a minute.',
    facts: [
      ['Year', '1952, with the IBM 701'],
      ['Maker', 'IBM'],
      ['Speed', '250 cards a minute on the 704, 709, 7090 and 7094'],
      ['Card', '80 columns, 187 x 83 mm'],
      ['Size', '806 x 749 x 803 mm'],
    ],
    story: [
      'It was made for IBM’s first large scientific computer, the 701, and stayed in use with those that followed, up to the 7094 beside it.',
      'A computer of this price was too dear to wait for cards. Large centres copied whole jobs from cards to tape on a smaller machine, and used this reader for the operator’s control cards. The three in it now send the system to its jobs on tape.',
      'Two rows of brushes read each card, one after the other.',
    ],
  },
  printer_ibm716: {
    short: 'The operator’s printer, with type wheels from an accounting machine.',
    facts: [
      ['Year', '1952, with the IBM 701'],
      ['Maker', 'IBM'],
      ['Speed', '150 lines a minute'],
      ['Type', '120 wheels, one for each place on the line'],
      ['Size', '1489 x 752 x 1194 mm'],
    ],
    story: [
      'The printing part comes from IBM’s 407 accounting machine. Every place on the line has a wheel of its own, which turns until its letter faces the paper and then strikes.',
      'With 150 lines a minute it was much too slow for the results of a 7094. Those went to tape and were printed elsewhere, while this one kept the operator informed.',
      'Here it prints the messages of IBSYS, the 7094’s operating system, as the emulator sends them.',
    ],
  },
  ibm3211: {
    short: 'A line printer for the largest System/370 machines: up to 2,000 lines a minute.',
    facts: [
      ['Year', '1981, with the MVS system beside it; the printer is of 1970'],
      ['Maker', 'IBM'],
      ['Kind', 'Impact line printer with a type train'],
      ['Speed', 'Up to 2,000 lines a minute'],
      ['Type', 'A train of 432 characters and 132 hammers'],
      ['Paper', 'Fan-fold, 14 7/8 inches wide'],
      ['Beside it', 'The 3811 control unit, which joins it to the mainframe'],
    ],
    story: [
      'A train of metal type runs along the line at speed, over and over. Behind the paper stands one hammer for every place on the line, and each strikes just as its letter goes past. So a whole line is there almost at once.',
      'On a mainframe like the IBM 3033 most work was done in batches. One handed in a job and came back for the listing. Paper went through a printer like this by the box, and the listing told what the job had done, how long it took and why it had failed.',
      'The MVS system at the terminal beside it has a printer of this type among its devices.',
      'No photograph of the inside was found for this model. Train, hammers, ribbon and tractors are named in IBM’s description of 1970, but their shapes here are estimates.',
    ],
  },
  cdc501: {
    short: 'The line printer of the CDC 6600’s day: a turning drum, 136 hammers and 1,000 lines a minute.',
    facts: [
      ['Year', '1964, with the CDC 6600'],
      ['Maker', 'Control Data Corporation'],
      ['Kind', 'Impact line printer with a drum'],
      ['Speed', '1,000 lines a minute'],
      ['Line', '136 characters, 64 kinds'],
      ['Paper', 'Fan-fold, here 14 7/8 inches wide'],
      ['Size', '1080 x 673 x 1298 mm'],
    ],
    story: [
      'Every character stands on the drum 136 times, once for each place on the line. The drum never stops. A hammer behind the paper strikes as the right character goes past, so in one turn of the drum the whole line is there.',
      'The ribbon is as wide as the paper and runs between it and the drum. The printed forms leave at the back and fold themselves into a pile.',
      'It works. When a job on the CDC 6600 beside it ends, its listing comes out here, and you can take the paper in hand. The job BUBBLE prints the photograph from its screen.',
      'No photograph shows every part of the inside. The drum, the hammers and the ribbon follow Control Data’s manual, but some of their shapes and places here are estimates.',
    ],
  },
  xerox8044: {
    short: 'The laser printer of the Xerox Star’s network. All the Stars in an office could send pages to it.',
    facts: [
      ['Year', '1981'],
      ['Maker', 'Xerox'],
      ['Kind', 'Laser printer on a network'],
      ['Connection', 'Ethernet, through a print server'],
      ['Paper', 'Single sheets from two cassettes'],
      ['Size', '560 x 660 x 910 mm'],
    ],
    story: [
      'The Star showed a page on its screen as it would look on paper, with real typefaces and drawings between the lines. That was only worth something with a printer that could do the same, and this was it.',
      'It did not belong to any one desk. The 8044 Print Server was three units: this printer, a processor in a box like the Star’s own, and a terminal. Every Star on the Ethernet could send its documents there, and people walked over to fetch them. Only the printer stands here.',
      'It works. Copy a document onto the Laser icon of the Star, and the page comes out face up in the bin in its left side, where you can take it in hand.',
    ],
  },
  cm2: {
    short: 'A black cube of cubes with 65,536 very small processors. Its red lamps show them at work.',
    facts: [
      ['Year', '1987'],
      ['Maker', 'Thinking Machines Corporation'],
      ['Processors', 'Up to 65,536, each working on one bit at a time, sixteen on a chip'],
      ['Lamps', '4,096, one for every chip of sixteen'],
      ['Size', '1473 x 1448 x 1575 mm'],
      ['Beside it', 'A front end computer, such as a Symbolics 3600, a VAX or a Sun, not shown here'],
    ],
    story: [
      'Most supercomputers of the 1980s had a few very fast processors. The Connection Machine had tens of thousands of simple ones that all did the same thing at the same moment, each to its own piece of the data.',
      'The case tells how it is put together. Tamiko Thiel, who led its design, made it a cube of cubes after the network inside, in which every chip is a corner of a cube of twelve dimensions.',
      'The machine had no screen or keyboard of its own. One worked at another computer, which sent it its orders. A CM-2 is in the collection of the Museum of Modern Art in New York.',
    ],
  },
  cm5: {
    short: 'Three tall cabinets in a stepped row, with panels of red lamps down their fronts.',
    facts: [
      ['Year', '1991'],
      ['Maker', 'Thinking Machines Corporation'],
      ['Processors', 'SPARC processors, with vector processors beside them'],
      ['Network', 'A fat tree: the links grow wider towards the trunk'],
      ['Shown here', 'Two cabinets for processors and one for the network'],
      ['Size', '5081 x 1909 x 2184 mm'],
    ],
    story: [
      'The company’s earlier machines were made of tens of thousands of tiny processors that marched in step. For the CM-5, announced in November 1991, it turned to ordinary SPARC processors that could each go their own way.',
      'Each cabinet stands a step behind its neighbour, so that the row runs like a bolt of lightning and every lamp panel can be seen from the front. This row follows the machine that stood at NASA’s Ames Research Center in 1993.',
      'It was the last computer the company brought to market.',
    ],
  },
  ibmz14: {
    short: 'A mainframe the size of two wardrobes, built for records that must never be out of reach.',
    facts: [
      ['Year', '2017'],
      ['Maker', 'IBM'],
      ['Processors', 'Up to 170 cores for the customer, at 5.2 GHz'],
      ['Memory', 'Up to 32 TB'],
      ['Shown here', 'Two frames, cooled by their own radiator and air'],
      ['Size', '1567 x 1862 x 2015 mm'],
    ],
    story: [
      'IBM announced the z14 on 17 July 2017 with one promise above the others: it could keep all of a company’s data encrypted all the time, in store and on its way, without a change to the programs.',
      'It belongs to the same family as the IBM 3033 in this museum, forty years on. A z14 had up to 170 processor cores for its owner’s work, and more that kept the machine itself going.',
      'Open the doors to see how it is divided: four drawers of processors, five of cards for disks and networks, and at each side a row of batteries and power converters.',
    ],
  },
  symbolics3600: {
    short: 'A computer built to run one language, Lisp: as large as a refrigerator, for one person at one screen.',
    facts: [
      ['Year', '1983'],
      ['Maker', 'Symbolics'],
      ['Word', '36 bits, and 7 more to find errors'],
      ['Keyboard', '88 keys, among them Hyper, Super and Meta'],
      ['Size', 'Cabinet 610 x 864 x 1676 mm'],
      ['System', 'Written in Lisp itself, later called Genera'],
    ],
    story: [
      'Symbolics came out of the Artificial Intelligence Laboratory of MIT, where people had built computers of their own for the language Lisp. In the 3600 every word in memory carries a few bits that say what kind of thing it holds, so that the machine itself can check the work of the program.',
      'Only the screen, the keyboard and the mouse stand on the desk. The cabinet beside it holds the processor, the disk and the tape drive.',
      'Machines of this family also ran the first Connection Machines, which had no console of their own. And on 15 March 1985 the company registered symbolics.com, the first name on the internet that ends in .com.',
    ],
  },
  indigo2: {
    short: 'SGI’s desktop workstation of 1993, in its first, teal case.',
    facts: [
      ['Year', '1993'],
      ['Maker', 'Silicon Graphics'],
      ['Processor', 'MIPS R4000, R4400 or R4600; later R8000 and R10000'],
      ['Graphics', 'Here XZ; later the IMPACT boards'],
      ['System', 'IRIX'],
    ],
    story: [
      'The Indigo2 stood between the small Indy and SGI’s cabinets: a case for the desk with room for larger graphics boards.',
      'The first ones were teal, like this. The later models with IMPACT graphics came in purple. In 1997 SGI brought out the Octane, which stands in this museum too.',
      'Behind the door in the front are the drives, and everything inside can be reached once the top is off.',
    ],
  },
  crayt3e: {
    short: 'Hundreds of processors in two tall cabinets, cooled by liquid that comes through red and blue hoses.',
    facts: [
      ['Year', '1995'],
      ['Maker', 'Cray Research'],
      ['Processors', 'DEC Alpha 21164; the design goes from 8 to 2,176 of them'],
      ['Network', 'A torus in three dimensions'],
      ['Shown here', 'Two cabinets, the size for up to 512 processors'],
      ['Size', '2286 x 2921 x 1981 mm'],
    ],
    story: [
      'The Cray X-MP in this museum has four processors, made by Cray itself. Eleven years after it the company built its largest machines from processors one could also buy in a workstation, and put its skill into the network that joins them.',
      'Each processor is linked to its neighbours on six sides, and the links at the edges run round to the opposite side, so that the network has no edge at all. In 1998 a T3E with 1,480 processors was the first computer to pass a teraflop, a million million sums a second, in real scientific work.',
      'The colours and the name plate follow mcurie, the T3E-900 of the NERSC computing centre in Berkeley, whose first two cabinets stood like this.',
    ],
  },
  deepblue: {
    short: 'The chess computer that beat world champion Garry Kasparov in a match in May 1997.',
    facts: [
      ['Year', '1997'],
      ['Maker', 'IBM'],
      ['Processors', '30 in an RS/6000 SP, with 480 chess chips'],
      ['Speed', 'Up to 200 million positions a second'],
      ['Result', '3½ to 2½ over six games'],
      ['Size', '2048 x 1143 x 2007 mm'],
    ],
    story: [
      'In February 1996 Kasparov lost the first game to Deep Blue but won the match. IBM’s team made the machine about twice as fast and came back in May 1997 to New York. This time the computer won, the first to beat a reigning world champion in a match.',
      'It is an ordinary IBM computer of its day with an extraordinary addition. Each of its thirty nodes had sixteen chips that could do nothing but chess.',
      'The machine was taken apart afterwards. One of its two frames is said to have gone to the National Museum of American History in Washington and the other to the Computer History Museum in California. They stand side by side here.',
      'The chess cards are drawn after IBM’s own film, which shows one from 1995. No picture of a card from 1997 was found, so the cards, the rear and the colours inside are partly estimates.',
    ],
  },
  ibm7094: {
    short: 'IBM’s large scientific computer of the early 1960s, with transistors in place of vacuum tubes.',
    facts: [
      ['Year', '1962'],
      ['Maker', 'IBM'],
      ['Memory', '32,768 words of 36 bits, in magnetic cores'],
      ['Speed', 'A memory cycle of 2 microseconds'],
      ['Index registers', 'Seven; the 7090 before it had three'],
      ['Shown here', 'The console, two of the main frames and three tape units'],
      ['Running', 'IBSYS, IBM’s own operating system, one FORTRAN job after another'],
    ],
    story: [
      'The 7094 came at the end of a line that began with the IBM 704 and its vacuum tubes. It could still run the older machines’ programs, and it could calculate with numbers of double length.',
      'The operator sat at the console, where rows of lamps showed what was in the registers. Programs and results came and went on magnetic tape.',
      'At MIT one of the first systems that let many people share one computer at the same time, CTSS, was developed on a 709, a 7090 and then a 7094. Its successor Multics is in this museum too.',
      'The machine works while you are near it. The s709 emulator by Paul Pierce and Dave Pitts runs in your browser at the speed of the real one, so even a small program takes about a minute: most of that goes to reading the system and the compiler from tape. Choose a job for it or write one yourself, in the FORTRAN of the day.',
      'The lamps show what is in the emulator’s registers at that moment. On the real console they changed far too fast to follow, and most of them looked half lit. The reels turn as the emulator reads and writes its tapes.',
      'The listing on the table is what the machine wrote on tape. Such a tape was usually carried to a smaller computer, an IBM 1401, which printed it.',
      'The card reader and the printer beside the console belong to the operator: the three cards in the reader send the system to its jobs on tape, and the printer tells what it is doing.',
      'The model follows a 7094 in a private collection. A complete machine had more frames than the two shown here.',
    ],
  },
  acpu128: {
    dated: 'Undated',
    short: 'A Soviet drum printer: 128 characters to a line, in Russian and Latin letters.',
    facts: [
      ['Year', 'Not known to us; the BESM-6 is from 1968'],
      ['Kind', 'Line printer with a type drum'],
      ['Version', 'АЦПУ-128-3М'],
      ['Line', '128 characters'],
      ['Paper', 'Fan-fold with holes along both edges'],
    ],
    story: [
      'АЦПУ stands for a device that prints letters and digits, and 128 for the characters in a line. Every character of the alphabet runs round a drum that never stops. Behind the paper is a hammer for each place in the line, and it strikes when the right letter passes.',
      'The alphabets share what looks alike. A, B, C, E, H, K, M, O, P, T and X were on the drum once, for Russian and Latin both, so a Fortran program in a listing is spelled with letters of two alphabets.',
      'The model follows one in the store of the Polytechnic Museum in Moscow. Which printer stood beside a given BESM-6 we do not know; a line of 128 characters was usual there.',
      'It works. Run a job on the BESM-6 here, and its listing comes out of the slot, where you can take it in hand.',
    ],
  },
  consul254: {
    dated: 'About 1972',
    short: 'An electric typewriter from Brno that a computer could type on.',
    facts: [
      ['Year', 'Made from about 1972'],
      ['Maker', 'Zbrojovka Brno, Czechoslovakia'],
      ['Kind', 'Electric typewriter for input and output'],
      ['Letters', 'Russian and Latin'],
      ['Paper', 'Single sheets or a roll'],
    ],
    story: [
      'Computers of the Eastern Bloc talked to their operators through typewriters like this one. A key does not print by itself: it tells the computer which letter was struck, and the computer has the letter typed.',
      'The name on the hood is the brand of the arms works in Brno, which made typewriters as well.',
      'It works. DISPAK, the operating system of the BESM-6 here, types its messages to the operator on it. The line ДАЙ А0 at the start is the operator’s: it gives the machine line printer 0.',
    ],
  },
  gould5000: {
    short: 'A printer without type or ribbon: it put down a line of charges and made them visible with toner.',
    facts: [
      ['Year', '1984, with the CRAY; it was advertised in 1973'],
      ['Maker', 'Gould, Data Systems Division'],
      ['Kind', 'Electrostatic printer and plotter'],
      ['Speed', '1,200 lines a minute'],
      ['Line', '132 characters'],
      ['Resolution', '100 dots to the inch'],
      ['Paper', 'Fan-fold or a roll'],
    ],
    story: [
      'Most printers of its day struck letters through a ribbon. This one has a row of fine points across the paper instead. They leave a pattern of charge on it, liquid toner sticks to the charge, and the line is there without a blow.',
      'Dots can form letters or a drawing, so it was a plotter as well. Gould’s advertisement of 1973 promised twice the speed of any other printer and plotter for small computers.',
      'Cray’s manual of 1984 names a Gould 5000, or a similar one from Calcomp, among the devices of the I/O Subsystem. That is why it stands here, next to the operators’ terminals.',
      'It works. What the CRAY here prints comes out of it, and you can take the paper in hand. Send it the job JMANDEL from the operator station, and a picture of the Mandelbrot set lies here a few seconds later.',
    ],
  },
  onyx2: {
    short: 'A graphics supercomputer as tall as a refrigerator, built to draw whole worlds in real time.',
    facts: [
      ['Year', '1996'],
      ['Maker', 'Silicon Graphics'],
      ['Graphics', 'InfiniteReality, here in its second version'],
      ['Shown here', 'One graphics module over one computing module, with a 20 inch monitor beside them'],
      ['System', 'IRIX'],
      ['Size', '740 x 990 x 1850 mm, without the table'],
    ],
    story: [
      'Flight simulators, wind tunnels on a screen, walks through buildings that did not exist yet: work like this needed a new picture sixty times a second, and in the 1990s that took a cabinet.',
      'The Onyx2 followed the Onyx of 1993. Inside it is a close relative of the Origin 2000 server: the modules pass data through a network of links instead of one shared bus, so that a larger machine is made by joining more of them.',
    ],
  },
  cpu_ibm3033: {
    short: 'The processor of a large IBM mainframe of 1977: seven frames of circuits, cooled by water.',
    facts: [
      ['Year', '1977'],
      ['Maker', 'IBM'],
      ['Family', 'System/370'],
      ['Shown here', 'Model U16, with 16 MB of memory'],
      ['Cooling', 'Water and air'],
      ['Size', '5613 x 2965 x 1981 mm'],
    ],
    story: [
      'A bank or an airline ran on a machine like this one. It had no screen and hardly a switch of its own: its operators sat at the console in front of it, and everybody else at terminals, often in other buildings.',
      'The frames stand in the shape of an H. Logic and memory are in the middle, the power supplies at the left end and the channels, which talk to the disks and tapes, at the back. The cables run under the raised floor.',
      'The terminal by the door is connected to MVS, the system that such machines ran.',
    ],
  },
  desk_ibm3036: {
    short: 'The desk from which two operators ran the IBM 3033.',
    facts: [
      ['Year', '1977'],
      ['Maker', 'IBM'],
      ['Displays', 'Two, each with a keyboard and a processor of its own'],
      ['Size', '1975 x 2286 x 1245 mm'],
    ],
    story: [
      'The desk holds two stations that are alike. One was for running the machine, the other for looking after it, and either could take over the work of the other.',
      'The small panel between the displays switches the whole installation on and off. A console with displays was still a new thing on machines of this size: the ones before it had walls of lamps and dials.',
    ],
  },
  pcdu_ibm3037: {
    short: 'The cabinet that fed the IBM 3033 with power and cool water.',
    facts: [
      ['Year', '1977'],
      ['Maker', 'IBM'],
      ['Power', 'Takes in current at 415 Hz and shares it out to the processor'],
      ['Cooling', 'Two pumps and a heat exchanger'],
      ['Size', '2451 x 813 x 1778 mm'],
    ],
    story: [
      'The left part deals with electricity, the right part with water. The pumps drive the processor’s own water round, and the heat exchanger hands its warmth over to the cold water of the building.',
      'The 3037 is as much a part of the computer as the processor: without it, the machine could not run.',
    ],
  },
  tape_ibm3420: {
    short: 'Three tape drives and their control unit, for reels of half inch tape.',
    facts: [
      ['Year', '1970'],
      ['Maker', 'IBM'],
      ['Shown here', 'A 3803 control unit at the left and three 3420 drives'],
      ['Tape', 'Half an inch wide, nine tracks'],
      ['Size', '3048 x 749 x 1702 mm'],
    ],
    story: [
      'Tape was for copies, for archives and for sending data from one place to another. Operators fetched the reels from a library and hung them on the drives when the system asked for them.',
      'The two tall columns under the reels hold loops of tape with a vacuum. The tape is so light there that it can start and stop in an instant, while the heavy reels follow behind.',
    ],
  },
  ctl_ibm3830: {
    short: 'The control unit between the mainframe and its disks.',
    facts: [
      ['Year', '1972, for this Model 2'],
      ['Maker', 'IBM'],
      ['Task', 'Carries out the processor’s orders to the disk drives'],
      ['Size', '1575 x 813 x 1524 mm'],
    ],
    story: [
      'A mainframe does not steer its disks itself. It hands the control unit a list of orders and goes on with other work, while this cabinet finds the place on the disk and moves the data.',
      'The control unit is a small computer with a program of its own, which it reads from a diskette when it is switched on.',
    ],
  },
  dasd_ibm3350: {
    short: 'Four disk drives in two cabinets, with the disks sealed in under the windows.',
    facts: [
      ['Year', '1975'],
      ['Maker', 'IBM'],
      ['Capacity', '317.5 MB on a drive, 1,270 MB in all four'],
      ['Disks', 'Eight of 14 inches in each drive'],
      ['Size', '2286 x 851 x 1181 mm'],
    ],
    story: [
      'Earlier large drives had packs of disks that an operator lifted out and changed. Here the disks and their heads are sealed together, which keeps the dust out and lets the heads fly closer.',
      'IBM calls its disks direct access storage: a program can go straight to any place on them, without winding through all that comes before it, as on tape.',
    ],
  },
  elea9003: {
    short: 'Italy’s transistor computer of 1959, with a shape drawn by Ettore Sottsass.',
    facts: [
      ['Year', '1959'],
      ['Maker', 'Olivetti'],
      ['Engineering', 'Mario Tchou and his laboratory'],
      ['Design', 'Ettore Sottsass'],
      ['Built with', 'Germanium transistors and diodes'],
      ['Award', 'Compasso d’Oro'],
    ],
    story: [
      'Olivetti made typewriters and calculators, and in the 1950s it set up a laboratory of its own for electronics, led by Mario Tchou. The Elea 9003 of 1959 was one of the first large computers in the world built with transistors throughout.',
      'Ettore Sottsass, a designer who worked for Olivetti as a consultant, drew it for the people who would stand among the cabinets all day. He won the Compasso d’Oro, Italy’s highest award for design, together with Tchou and Roberto Olivetti.',
      'Tchou died in a car crash in 1961, a year after Adriano Olivetti, and the company sold its electronics division in 1964. One Elea 9003 is kept in working order at a technical school in Tuscany.',
    ],
  },
};

/** The year on a card and in a list. */
export const yearOn = ({ id, year, era_year }: EnrichedVM) => EXHIBITS[id]?.dated ?? era_year ?? year;

/** The machines of the hall without a station, as rows of the lineup: a
 *  `showcase` is what nobody can drive. */
export function exhibitRows(tour: Tour): EnrichedVM[] {
  const machines = new Map(tour.parts.flatMap((part) => part.machines
    .filter(({ station }) => station === false).map((machine) => [machine.id, { machine, accent: part.color }])));
  return [...machines.values()].map(({ machine: { id, name, year }, accent }) => ({
    id, displayName: name, year: EXHIBITS[id]?.dated ?? year, era_year: year, blurb: EXHIBITS[id]?.short ?? '',
    lineage: '', arch: '', accent: accent ?? '#94131a', era: '', eraLabel: '', eraSoftware: [], periodBrowser: '', iconicApps: [],
    order: 0, archetypeId: 'beige-tower-crt', transport: 'showcase',
  }));
}

/** The brochure of a machine without a station, in the form the stations' have. */
export function brochureOf({ id, displayName, year }: EnrichedVM): { doc: PosterDoc; facts: [string, string][] } | undefined {
  const about = EXHIBITS[id];
  if (!about) return undefined;
  const picture = `/posters/${id}/desktop.webp`;
  return {
    facts: about.facts,
    doc: {
      title: displayName,
      subtitle: [year, about.facts.find(([label]) => label === 'Maker')?.[1]].filter(Boolean).join(' · '),
      hero: picture,
      images: [{ src: picture, alt: `The museum’s model of the ${displayName}`, caption: 'The museum’s own model.' }],
      blocks: about.story.map((text) => ({ kind: 'paragraph', runs: [{ kind: 'text', text }] })),
    },
  };
}
