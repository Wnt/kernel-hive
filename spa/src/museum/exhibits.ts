import type { EnrichedVM, PosterDoc } from '../types';
import type { Tour } from './hall/tour';

/** What the page says about a machine that has no station: one looks at it,
 *  reads about it and takes it apart, but no system runs on it here. */
interface Exhibit {
  /** For the card beside it. */
  short: string;
  facts: [string, string][];
  story: string[];
  /** Nobody we could ask knows when it came out: it stands among the machines it worked with. */
  undated?: boolean;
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
  acpu128: {
    undated: true,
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
    undated: true,
    short: 'An electric typewriter from Brno that a computer could type on.',
    facts: [
      ['Year', 'Not known to us; the BESM-6 is from 1968'],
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
  voyager: {
    short: 'A whole Sun workstation behind a flat colour screen. It had no fan and could run on a battery.',
    facts: [
      ['Year', '1994'],
      ['Maker', 'Sun Microsystems'],
      ['Processor', 'microSPARC II at 60 MHz'],
      ['Memory', '16 MB, up to 80 MB'],
      ['Screen', '12-inch colour panel, 1024 x 768'],
      ['Weight', '13 pounds, 5.9 kg'],
      ['Price', '14,999 dollars with the colour panel'],
      ['System', 'Solaris 2.3'],
    ],
    story: [
      'In March 1994 a Unix workstation was a box under a heavy picture tube. Sun put all of it behind a flat panel, on a third of the desk space of its SPARCstation 10, with Ethernet, SCSI, ISDN and stereo sound still on board. An infrared port on the front edge was meant for the pocket computers of the day.',
      'Sun sold it both as a quiet desktop machine and as one to carry from place to place: there was a case for it, and a lithium-ion battery that was promised to last two hours. PC Week tried one that spring and called it “more of a luggable than a laptop”, too large to be used on an aeroplane.',
      'A flat screen on a small foot with the computer behind it became an ordinary sight on desks about ten years later.',
    ],
  },
  ultra80: {
    short: 'Room for four processors in a case that fits beside a desk.',
    facts: [
      ['Year', '1999'],
      ['Maker', 'Sun Microsystems'],
      ['Processors', 'One, two or four UltraSPARC II at 450 MHz'],
      ['Memory', 'Up to 4 GB'],
      ['Graphics', 'Elite3D'],
      ['Price', 'From 15,635 dollars, without a monitor'],
    ],
    story: [
      'Four processors in one computer usually meant a server in a machine room. The Ultra 80 of November 1999 put them beside a desk, for people who designed chips, engines and buildings and could keep all four busy.',
      'A year later the Sun Blade 1000 came with half as many processors of the next generation, in a case built on the same frame. In this room and the next you can compare the two: the rear sheets are the same.',
    ],
  },
  blade1000: {
    short: 'The first computer with the UltraSPARC III processor.',
    facts: [
      ['Year', '2000'],
      ['Maker', 'Sun Microsystems'],
      ['Processors', 'One or two UltraSPARC III, 600 to 900 MHz'],
      ['Memory', 'Up to 8 GB'],
      ['Connections', 'USB, FireWire and Fibre Channel'],
    ],
    story: [
      'The Sun Blade 1000 was announced in October 2000 as the first system built on the UltraSPARC III. The name sounds like a thin card in a rack, but this blade is a tower of 254 by 452 by 602 millimetres.',
      'Its back shows a company opening up. USB and FireWire, which came from the world of PCs and Macs, sit beside a Fibre Channel port for storage networks, and the keyboard and the mouse are USB as well.',
    ],
  },
  ultra45: {
    short: 'Sun’s UltraSPARC workstation of 2006, behind a front of some 2,800 hexagonal holes.',
    facts: [
      ['Year', '2006'],
      ['Maker', 'Sun Microsystems'],
      ['Processors', 'One or two UltraSPARC IIIi at 1.6 GHz'],
      ['Memory', 'Up to 16 GB'],
      ['System', 'Solaris 10'],
    ],
    story: [
      'By 2006 Sun also sold workstations with AMD processors. The Ultra 45 was for those whose programs were written for SPARC and had to stay there.',
      'The front is a sheet with some 2,800 six-sided holes, five millimetres apart. The foot is turned out for a reason: Sun’s guide asks for it, so that the tall case does not tip over.',
    ],
  },
  g5: {
    short: 'A 64-bit Mac in an aluminium case that breathes through its whole front.',
    facts: [
      ['Year', '2004; the first Power Mac G5 came out in 2003'],
      ['Maker', 'Apple'],
      ['Processors', 'One or two PowerPC G5 (IBM PowerPC 970)'],
      ['Screen', '20-inch aluminium Cinema Display'],
      ['System', 'Mac OS X'],
    ],
    story: [
      'Apple introduced the Power Mac G5 in June 2003 as “the world’s fastest personal computer”, a claim it backed with its own tests against Dell’s fastest PCs. The processor came from IBM, and it was the first with 64 bits in a Mac.',
      'The case is a plain aluminium box with handles at the top and the bottom. Thousands of small holes at the front and the back let air through, because the processor ran hot; the fastest model of 2004 was cooled with liquid. This is one of the air-cooled ones.',
      'Virginia Tech built a supercomputer out of 1,100 of them in 2003. The aluminium box outlived its processor: when Apple changed to Intel in 2006, the Mac Pro kept nearly the same case.',
    ],
  },
  g4cube: {
    short: 'A whole Mac hanging in a block of clear plastic, without a fan. It was sold for one year.',
    facts: [
      ['Year', '2000'],
      ['Maker', 'Apple'],
      ['Processor', 'PowerPC G4 at 450 MHz'],
      ['Size', '20 x 20 x 25 cm'],
      ['Price', '1,799 dollars'],
      ['System', 'Mac OS 9'],
    ],
    story: [
      'The Cube was shown in July 2000. The computer hangs in the upper part of a clear shell, and air rises through it from below and out at the top, so it needs no fan and makes hardly a sound.',
      'It cost 200 dollars more than the cheapest Power Mac G4, which was larger, could be expanded and was about as fast. Some buyers also saw fine lines in the clear plastic and took them for cracks. Apple sold about 150,000, a third of what it had hoped for, and put the Cube on ice on 3 July 2001. It never came back.',
    ],
  },
  fuel: {
    short: 'The last kind of workstation SGI built around a MIPS processor. It came in bright red.',
    facts: [
      ['Year', '2002'],
      ['Maker', 'SGI, formerly Silicon Graphics'],
      ['Processor', 'One MIPS R14000 at 500 or 600 MHz, later an R16000'],
      ['Graphics', 'VPro V10 or V12'],
      ['System', 'IRIX 6.5'],
    ],
    story: [
      'By January 2002 an ordinary PC with a good graphics card did much of what SGI’s workstations had been bought for. The Fuel was the company’s answer for those who had years of work in IRIX programs: one MIPS processor and the VPro graphics of the larger machines, in a red tower.',
      'Faster processors followed, up to 800 and in rare cases 900 MHz, but no new line of MIPS workstations came after it. The SGI story in this museum ends here; it begins with the Indy, a few rooms back.',
    ],
  },
  octane: {
    short: 'SGI’s desk-side machine for film, design and science, with room for two processors.',
    facts: [
      ['Year', '1997'],
      ['Maker', 'Silicon Graphics'],
      ['Processors', 'One or two MIPS R10000, later R12000 and R14000'],
      ['Graphics', 'SI, SSI or MXI at first, VPro in the Octane2'],
      ['Price', '29,495 dollars with a 175 MHz processor and SI graphics, spring 1997'],
      ['System', 'IRIX'],
    ],
    story: [
      'Inside most computers of 1997 the processor, the memory and the graphics took turns on one shared bus. In the Octane they meet at a crossbar, a switch that lets several pairs talk at the same time. SGI used the same idea in its large servers of the day.',
      'The computer is built from blocks that slide in from the back, so that a processor or a graphics board could be changed without taking the case apart.',
      'It was a familiar sight in film effects houses, design offices and laboratories, and it stayed in SGI’s range, with faster parts, into the 2000s.',
    ],
  },
  o2: {
    short: 'A small SGI workstation whose graphics, video and processor all shared one memory.',
    facts: [
      ['Year', '1996'],
      ['Maker', 'Silicon Graphics'],
      ['Processor', 'MIPS R5000 or R10000, later RM7000 and R12000'],
      ['Memory', 'One pool for programs, textures and the picture'],
      ['System', 'IRIX 6.3 at first'],
    ],
    story: [
      'The O2 took over from the Indy as SGI’s smallest workstation in October 1996. An ordinary graphics card has a memory of its own, and a picture that does not fit there has to be fetched piece by piece. The O2 has one memory for everything, so a texture could be as large as the memory allowed, and a video picture could be laid on a surface without being copied.',
      'That made it a favourite for video work and for moving through large images, even though its processor was not the fastest. The curved blue-green case was as much a part of it as the chips.',
    ],
  },
  onyx: {
    short: 'A graphics supercomputer the size of a refrigerator, built to draw whole worlds in real time.',
    facts: [
      ['Year', '1996; the first Onyx came out in 1993'],
      ['Maker', 'Silicon Graphics'],
      ['Processors', 'MIPS R10000 at 195 MHz, up to four on a board'],
      ['Graphics', 'InfiniteReality'],
      ['System', 'IRIX'],
    ],
    story: [
      'Flight simulators, wind tunnels on a screen, walks through buildings that did not exist yet: work like this needed a new picture sixty times a second, and in 1996 that took a cabinet. InfiniteReality was designed for that rate, and it was made for the Onyx family alone.',
      'Early development systems for the Nintendo 64 were Onyx machines as well. Together with the programs they cost from 100,000 to 250,000 dollars, for games that would run on a console a child could carry.',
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
  pdp1: {
    short: 'Digital’s first computer. One person could sit down at it, and some of them wrote Spacewar!',
    facts: [
      ['Year', '1959; first delivered in 1960'],
      ['Maker', 'Digital Equipment Corporation'],
      ['Designer', 'Ben Gurley'],
      ['Word', '18 bits'],
      ['Memory', '4,096 words of magnetic cores, more as an option'],
      ['Price', 'From 120,000 dollars'],
      ['Built', '53'],
    ],
    story: [
      'A computer of 1960 usually stood behind glass. One handed in a stack of cards and came back for the answer the next day. The PDP-1 had a screen, a typewriter and a row of switches, and it answered the person who sat in front of it.',
      'Ben Gurley designed it in about three and a half months. DEC gave one to MIT, where students stayed up with it at night. In 1962 Steve Russell and his friends had two spaceships circling a star on its round screen, firing at each other: Spacewar!, one of the first computer games.',
      'Only 53 were built, but the way of working that began here, one person and one screen, is the one you are using now.',
    ],
  },
  cdc6600: {
    short: 'The fastest computer in the world from 1964 to 1969, designed by a team of 34.',
    facts: [
      ['Year', '1964'],
      ['Maker', 'Control Data Corporation'],
      ['Designers', 'Seymour Cray and Jim Thornton'],
      ['Word', '60 bits'],
      ['Speed', 'Up to 3 million floating-point operations a second'],
      ['Cooling', 'Freon in pipes along the modules'],
    ],
    story: [
      'Seymour Cray wanted to work away from the head office, so Control Data built him a laboratory near his home in Chippewa Falls. The computer that came out of it was about three times as fast as the one before it on top of the list, and it stayed the fastest for five years.',
      'Its central processor does nothing but calculate. Ten small peripheral processors take care of the disks, the tapes and the two round screens on the desk. Transistors are packed so tightly between the circuit boards that air could not cool them, so Freon runs through the cabinet.',
      'The head of IBM, Thomas Watson Jr., asked his staff in a famous memo how a laboratory of 34 people had beaten them. The answer stood in the next generation too: Cray went on to the CDC 7600 and to the Cray-1, whose descendant is in the room of 1984.',
    ],
  },
  besm6: {
    short: 'The Soviet Union’s own supercomputer. It was built for almost twenty years.',
    facts: [
      ['Year', '1968'],
      ['Maker', 'SAM plant, Moscow'],
      ['Designer', 'Sergei Lebedev and his institute in Moscow'],
      ['Word', '48 bits'],
      ['Speed', 'About a million operations a second'],
      ['Built with', '60,000 transistors and 180,000 diodes'],
      ['Built', '355, until 1987'],
    ],
    story: [
      'BESM stands for Bolshaya Elektronno-Schetnaya Mashina, a large electronic calculating machine. The sixth of the line was designed in the 1960s by the team of Sergei Lebedev. It did not copy any Western machine: like the fastest of those it began on the next instructions before the last one was finished, with up to fourteen on the way at once.',
      'It worked in universities, in design offices and in the space programme. In 1975 a BESM-6 was part of the control system for Apollo-Soyuz, the flight on which an American and a Soviet spacecraft met in orbit.',
      'Modelled here are the four cabinets that the Science Museum in London has on show: the buffer registers, the control unit, the arithmetic unit and the control of the outside devices, each with a desk of its own. The magnetic core memory, the drums and the tape units stood apart from them.',
      'The last of 355 left the factory in 1987. By then a generation of Soviet programmers had learned their trade on it.',
    ],
  },
  pdp7: {
    short: 'Unix was born on a machine like this in 1969, on one that nobody else was using.',
    facts: [
      ['Year', '1964'],
      ['Maker', 'Digital Equipment Corporation'],
      ['Word', '18 bits'],
      ['Memory', '4,096 words, more as an option'],
      ['Price', '72,000 dollars'],
      ['Sold', '120, with the PDP-7A'],
    ],
    story: [
      'The PDP-7 was a cheaper follower of the PDP-1, bought for laboratories and for work with displays. It would be a footnote but for one of them at Bell Labs in New Jersey.',
      'Ken Thompson had written Space Travel, a game in which one flies through the solar system and tries to land. On the company’s large computer a round of it cost real money. He found a PDP-7 with a good screen that was little used, moved the game there, and then began to write the programs he missed: a file system, a shell, an editor. In 1969 that was Unix.',
      'Many of the machines in the later rooms of this museum run something that goes back to it. A PDP-7 has been restored in Oslo.',
    ],
  },
};

/** The year on a card and in a list. An undated one has a year only for its place among the others. */
export const yearOn = ({ year, era_year }: EnrichedVM) => (year === 'Undated' ? year : era_year ?? year);

/** The machines of the hall without a station, as rows of the lineup: a
 *  `showcase` is what nobody can drive. */
export function exhibitRows(tour: Tour): EnrichedVM[] {
  const machines = new Map(tour.parts.flatMap((part) => part.machines
    .filter(({ station }) => station === false).map((machine) => [machine.id, { machine, accent: part.color }])));
  return [...machines.values()].map(({ machine: { id, name, year }, accent }) => ({
    id, displayName: name, year: EXHIBITS[id]?.undated ? 'Undated' : year, era_year: year, blurb: EXHIBITS[id]?.short ?? '',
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
