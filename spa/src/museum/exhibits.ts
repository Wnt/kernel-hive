import type { EnrichedVM, PosterDoc } from '../types';
import type { Tour } from './hall/engine';

/** What the page says about a machine that has no station: one looks at it,
 *  reads about it and takes it apart, but no system runs on it here. */
interface Exhibit {
  /** For the card beside it. */
  short: string;
  facts: [string, string][];
  story: string[];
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
};

/** The machines of the hall without a station, as rows of the lineup: a
 *  `showcase` is what nobody can drive. */
export function exhibitRows(tour: Tour): EnrichedVM[] {
  const machines = new Map(tour.parts.flatMap((part) => part.machines
    .filter(({ station }) => station === false).map((machine) => [machine.id, { machine, accent: part.color }])));
  return [...machines.values()].map(({ machine: { id, name, year }, accent }) => ({
    id, displayName: name, year, era_year: year, blurb: EXHIBITS[id]?.short ?? '',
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
      subtitle: `${year} · ${about.facts.find(([label]) => label === 'Maker')?.[1] ?? ''}`,
      hero: picture,
      images: [{ src: picture, alt: `The museum’s model of the ${displayName}`, caption: 'The museum’s own model.' }],
      blocks: about.story.map((text) => ({ kind: 'paragraph', runs: [{ kind: 'text', text }] })),
    },
  };
}
