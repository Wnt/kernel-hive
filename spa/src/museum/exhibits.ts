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
    short: 'A supercomputer you can sit on: the padded bench around the foot covers the power supplies.',
    facts: [
      ['Year', '1984'],
      ['Maker', 'Cray Research'],
      ['Kind', 'Supercomputer'],
      ['Processors', 'Four, 105 MHz'],
      ['Size', '2.8 x 2.4 x 2.0 m'],
    ],
    story: [
      'For a couple of years in the middle of the 1980s, no computer was faster than the Cray X-MP. Most of its customers were laboratories with physics or engineering to calculate. One with four processors cost about 15 million dollars, and the disks were extra.',
      'In 1984 Cray Research lent some hours on its own machines in Minnesota to the computer graphics group at Lucasfilm, hoping that they would buy one. The group was making The Adventures of André & Wally B., a cartoon of two minutes about an android and a bee. Even with the Crays and more than a dozen smaller computers, they ran out of time. When the film was first shown that July, about six seconds of it were still wire outlines moving over finished backgrounds. The complete version followed in August.',
      'Lucasfilm didn’t buy a Cray. Two years later the group became a company called Pixar.',
    ],
  },
  reader_ibm711: {
    short: 'The three cards lying in this reader are enough to set the IBM 7094 to work on its tapes.',
    facts: [
      ['Year', '1952'],
      ['Maker', 'IBM'],
      ['Kind', 'Punched card reader'],
      ['Speed', '250 cards a minute'],
      ['Size', '0.8 x 0.7 x 0.8 m'],
    ],
    story: [
      'Programs went into IBM’s big scientific computers through this reader, as holes in stiff paper cards. One Friday afternoon in April 1957 the post brought a box of about 2,000 cards to a laboratory near Pittsburgh that worked on nuclear reactors. There was no letter with it and nothing written on the box.',
      'Herb Bright and two colleagues guessed what it might be. IBM had been working on a program called Fortran, which would let people write formulas almost as they do on paper and leave the computer to work out its own instructions. They put blank tapes on every drive, fed the cards into the reader a handful at a time, and watched. The computer took them all, wound back the tapes and stopped. By the end of the day they had run a program of their own on it.',
      'At 250 cards a minute the reader was slow for such expensive computers. Large centres copied their cards to tape on a smaller machine first.',
    ],
  },
  printer_ibm716: {
    short: 'Messages from the IBM 7094’s operating system are printed here for its operator to read.',
    facts: [
      ['Year', '1952'],
      ['Maker', 'IBM'],
      ['Kind', 'Line printer'],
      ['Speed', '150 lines a minute'],
      ['Size', '1.5 x 0.8 x 1.2 m'],
    ],
    story: [
      'This printer was wired straight to the computer, which had to be kept from wasting time on it. At 150 lines a minute it was far too slow for long results. Those were written on tape and printed later on another machine.',
      'Mary Ann Mansigh, a new programmer at the Livermore laboratory in California in the 1950s, was told to have a program of hers printed directly. The printer started up and wrote: “What the hell are you doing printing on line? Horrors, I say!” She turned to the computer and said, “They told me to!” One of her colleagues told the story many years later.',
      'Each of the 120 places on a line has a small wheel with all the letters and digits on its rim. The wheels turn until the right characters face the paper, and then they strike. The mechanism came from an IBM accounting machine.',
    ],
  },
  ibm3211: {
    short: 'A job sent from the terminal beside it is printed here, together with a record of what the system did.',
    facts: [
      ['Year', '1981, printer from 1970'],
      ['Maker', 'IBM'],
      ['Kind', 'Line printer'],
      ['Speed', '2,000 lines a minute'],
      ['Size', '2.2 x 0.7 x 1.4 m'],
    ],
    story: [
      'Never leave a coffee on this printer. When it runs out of paper or the paper jams, the big cover opens by itself, and whatever stood on it slides off. Paper does run out quickly, for at full speed the 3211 gets through a whole box in ten minutes.',
      'The type sits on a train of little metal blocks that races round and round across the paper. There is a hammer for each of the 132 places on a line, and it knocks the right letter against the paper just as it passes.',
      'On a computer like the IBM 3033 most people never saw the machine that did their work. They handed in a job, came back later and picked up a stack of paper.',
    ],
  },
  cdc501: {
    short: 'Loud, quick and still in use: whatever a job on the CDC 6600 prints comes out at the back.',
    facts: [
      ['Year', '1964, with the CDC 6600'],
      ['Maker', 'Control Data Corporation'],
      ['Kind', 'Line printer'],
      ['Speed', '1,000 lines a minute'],
      ['Size', '1.1 x 0.7 x 1.3 m'],
    ],
    story: [
      'A salesman who sold CDC 6600s in the 1960s sometimes took his child along to his customers. Many years later Brett Brennan still remembered what they were allowed to do with the most powerful computer in the world: draw pictures on its screens, punch their name into cards, and make the line printer play Christmas songs.',
      'A line printer gets through paper a whole line at a time. In this one a metal drum with all the characters spins without stopping, and 136 hammers knock the paper against it, each at the moment its letter comes round.',
      'Run a job on the CDC 6600 and you can pick up its pages here. BUBBLE prints the picture from its screen.',
    ],
  },
  xeroxdover: {
    short: 'Print something on the Xerox Alto and the page comes out here, face up, at the left end.',
    facts: [
      ['Year', '1976'],
      ['Maker', 'Xerox PARC'],
      ['Kind', 'Laser printer'],
      ['Speed', 'About a page a second'],
      ['Size', '1.7 x 0.8 x 1.1 m'],
    ],
    story: [
      'Under the covers this is a used photocopier. A small group at PARC, the Xerox laboratory where the Alto was made, bought old machines from the company’s own copier division and put lasers in them. They sent the lenses and mirrors back, and the division took them off the bill.',
      'Several dozen were built, for offices inside Xerox and for universities. Each had an Alto to itself that worked out the pages. Bert Sutherland, who managed one of PARC’s laboratories, still got papers from universities years later in which he could recognise the Dover by its typefaces.',
      'In 1977 Xerox called its managers from all over the world to a meeting in Florida, and PARC was to show them what it had made. The show was rehearsed on a film stage in Hollywood, with Altos and Dovers going back and forth from Palo Alto. In Florida a cooling truck had to be hired from the airport to keep the machines from overheating.',
    ],
  },
  xerox8044: {
    short: 'Copy a document onto the Laser icon of the Xerox Star and it comes out here, face up, on the left side.',
    facts: [
      ['Year', '1981'],
      ['Maker', 'Xerox'],
      ['Kind', 'Laser printer'],
      ['Speed', '12 pages a minute'],
      ['Size', '0.6 x 0.7 x 0.9 m'],
    ],
    story: [
      'Xerox already made a laser printer when the Star came out, but it was huge and meant for jobs like telephone bills. For an office they rebuilt one of their medium-sized photocopiers. It was joined to the network by a computer of its own, so everybody with a Star could print on it.',
      'They could print on the others as well. Dave Curbow, who worked for Xerox in El Segundo, near Los Angeles, could look through the company’s network for a printer close to the person he was writing to, whether in Palo Alto, Tokyo or Welyn Garden City in England. The pages came out there, and nothing had to be posted.',
      'A page looked on paper as it did on the Star’s screen, with the same typefaces and drawings.',
    ],
  },
  cm2: {
    short: 'Each red lamp belongs to a chip with sixteen processors on it. There are 4,096 of them.',
    facts: [
      ['Year', '1987'],
      ['Maker', 'Thinking Machines Corporation'],
      ['Kind', 'Supercomputer'],
      ['Processors', 'Up to 65,536 very simple ones'],
      ['Size', '1.5 x 1.4 x 1.6 m'],
    ],
    story: [
      'The Connection Machine split a problem among tens of thousands of small processors, which all carried out the same instruction at the same moment, each on a different piece of the data. This is the second model.',
      'The company was started by people straight out of MIT, and in its first summer they had the physicist Richard Feynman on the staff. He walked in, saluted and asked the boss for his assignment. He called the first one they offered a bunch of baloney, so they sent him out to buy pencils. By the time he came back they had thought of something: would messages between the processors get stuck on the way? The engineers had worked out that every chip needed room for seven waiting messages. Feynman, using mathematics they found odd for the purpose, said five.',
      'They decided to play safe and ignore him. Months later the chip turned out to be slightly too big to manufacture, and the only cure was to cut the seven to five. The chips worked. All this happened with the first model, the CM-1.',
    ],
  },
  cm5: {
    short: 'Its panels of red lamps got it a part in Jurassic Park, as the computer that runs the island.',
    facts: [
      ['Year', '1991'],
      ['Maker', 'Thinking Machines Corporation'],
      ['Kind', 'Supercomputer'],
      ['Processors', 'SPARC, with vector units'],
      ['Size', '5.1 x 1.9 x 2.2 m'],
    ],
    story: [
      'In Michael Crichton’s novel, the dinosaurs of Jurassic Park are looked after by a Cray. The film of 1993 has a Connection Machine CM-5 in the control room instead, and the lamps must have helped. Operators could read from them how busy the processors were, or find a fault, but the panels could also be set to show moving patterns that meant nothing at all.',
      'The CM-5 was a supercomputer that joined hundreds of ordinary processors, the kind found in office workstations of the time. One went to the NSA, the American intelligence agency, which used it for calculations until 1997 and is said to have paid 25 million dollars. In the summer the film came out, a CM-5 was the fastest computer in the world.',
      'Customers like that were few, and public money for science was being cut. Thinking Machines lost 17 million dollars in 1992 and filed for bankruptcy in August 1994.',
    ],
  },
  ibmz14: {
    short: 'Banks and card companies buy these. Open the doors to see the drawers of processors and the batteries.',
    facts: [
      ['Year', '2017'],
      ['Maker', 'IBM'],
      ['Kind', 'Mainframe computer'],
      ['Processors', 'Up to 170, 5.2 GHz'],
      ['Size', '1.6 x 1.9 x 2.0 m'],
    ],
    story: [
      'If you paid for something by card in 2017, a mainframe probably handled the payment. IBM said that year that 87 per cent of all credit card transactions went through its mainframes, and that 92 of the world’s hundred largest banks relied on them. The z14 was the new model, a descendant of the IBM 3033 in this museum.',
      'IBM sold it on encryption. Stolen records were in the news all the time, and hardly any of them had been scrambled to make them useless to a thief, because doing it for everything slowed a computer down too much. The z14 had enough circuits set aside for the job to encrypt all of a company’s data all the time, without changes to the programs.',
      'That leaves the keys as the thing worth stealing. They’re kept in a part that watches for tampering, and at any sign of a break-in it makes them invalid.',
    ],
  },
  symbolics3600: {
    short: 'The cabinet is as big as a refrigerator, and all of it worked for the one person at the desk.',
    facts: [
      ['Year', '1983'],
      ['Maker', 'Symbolics'],
      ['Kind', 'Computer for artificial intelligence'],
      ['Processors', 'One, 36-bit, built for Lisp'],
      ['Size', 'Cabinet 0.6 x 0.9 x 1.7 m'],
    ],
    story: [
      'Lisp was the programming language of artificial intelligence research, and it ran slowly on ordinary computers. At MIT’s Artificial Intelligence Laboratory people built a computer specially for it. Around 1980 some of them left to sell such machines, but they couldn’t agree on how to run a company, so they founded two: Symbolics, which made the 3600, and Lisp Machines Incorporated.',
      'Richard Stallman, a programmer who stayed at the laboratory, was angry with Symbolics, which no longer let MIT pass its improvements on to the other company. For two years, by his account, he read the announcement of each new Symbolics version and wrote the same features himself, for the rival. Dan Weinreb, one of the founders of Symbolics, called Stallman’s charge that the company had stabbed others in the back “pure hogwash”.',
      'Stallman then turned to writing a system that everybody would be free to share. He named it GNU, and much of it is in use today together with Linux.',
    ],
  },
  crayt3e: {
    short: 'Liquid runs through the red and blue hoses to carry the heat away from the processors.',
    facts: [
      ['Year', '1995'],
      ['Maker', 'Cray Research'],
      ['Kind', 'Supercomputer'],
      ['Processors', 'Up to 2,176 DEC Alpha 21164'],
      ['Size', '2.3 x 2.9 x 2.0 m'],
    ],
    story: [
      'One weekend in November 1998, a team from two American national laboratories tried its program on a Cray T3E with 1,480 processors that was still at the factory in Minnesota. The program worked out how the atoms in a piece of iron behave as magnets, and it ran at just over a million million calculations a second. No program doing real scientific work had been that fast before.',
      'They had come to it by degrees. The same program had run on 512 processors at a computing centre in Berkeley, then on 1,024 elsewhere. In a T3E every processor has its own memory and is linked to six neighbours, so a problem has to be cut into pieces that the processors can work on side by side.',
      'The T3E in Berkeley was called mcurie, after Marie Curie. About 900 people had accounts on it in 1999, and the cabinets here have its colours.',
    ],
  },
  deepblue: {
    short: 'The computer that played chess against Garry Kasparov in 1997, and won by a single point.',
    facts: [
      ['Year', '1997'],
      ['Maker', 'IBM'],
      ['Kind', 'Chess computer'],
      ['Speed', '200 million positions a second'],
      ['Size', '2.0 x 1.1 x 2.0 m'],
    ],
    story: [
      'Garry Kasparov, the world chess champion, beat Deep Blue in the first game of their match in New York in May 1997. Near the end the computer made a move that Kasparov couldn’t understand. It was a bug, one of IBM’s programmers said years later: Deep Blue had failed to choose, and picked a move at random. He thought it may have made Kasparov believe the computer was cleverer than it was.',
      'In the second game the computer turned down a chance to win pawns and played a quiet move that seemed too clever for a machine. Kasparov resigned. The next morning his friends told him that the position had been a draw. He accused IBM of having had a grandmaster help the computer.',
      'The next three games were drawn, and Deep Blue won the sixth. Inside the two cabinets is an ordinary large IBM computer to which 480 chips had been added that could do nothing but chess.',
    ],
  },
  ibm7094: {
    short: 'It runs FORTRAN programs while you’re near it. Give it one of ours or write your own.',
    facts: [
      ['Year', '1962'],
      ['Maker', 'IBM'],
      ['Kind', 'Computer for science and engineering'],
      ['Memory', '32,768 words, about 150 KB'],
      ['Size', 'Console 1.5 x 1.0 x 1.2 m'],
    ],
    story: [
      'A 7094 cost about 3.5 million dollars, so it was kept busy. Programs went in one after another on magnetic tape, and you came back later for the printed answers.',
      'IBM let MIT have its big computers free or at a discount, and in return kept one of the three daily shifts in the early 1960s. The president of IBM raced yachts on Long Island Sound, where each boat got a handicap from a complicated formula. The cards for that calculation lay ready at MIT. When a request came, the operators had to stop whatever was running and do the yachts first.',
      'Here your program goes ahead of the museum’s. Choose one or write it yourself in FORTRAN, and an emulator in your browser runs it at the speed of the real computer. Even a small one takes about a minute, mostly for reading the compiler from tape. The lamps and reels follow the work, and the listing appears on the table.',
    ],
  },
  acpu128: {
    dated: 'Undated',
    short: 'Its listings mix two alphabets, for a Russian В and a Latin B were the same piece of metal.',
    facts: [
      ['Year', 'Not known'],
      ['Maker', 'Unknown'],
      ['Kind', 'Line printer'],
      ['Capacity', '128 characters to a line'],
      ['Size', 'Unknown'],
    ],
    story: [
      'The big Soviet computer BESM-6 printed on machines like this one, a whole line at a stroke. One user remembers that the paper shot up nearly to the ceiling if you forgot to close the lid. Another worked where there were six of them. When a program crashed, the contents of its memory were sent to all six at once, and in the rooms next door it sounded like a very long burst of machine-gun fire.',
      'The letters stand on a drum that never stops turning. Russian and Latin share those that look alike, such as A, K, M and T, so a program written in English words comes out in a mixture of both alphabets.',
      'When you run a job on the BESM-6 here, its pages come out of the slot at the front, and you can take them with you.',
    ],
  },
  consul254: {
    dated: 'About 1972',
    short: 'The BESM-6 types its messages to the operator on this machine, in Russian capitals.',
    facts: [
      ['Year', 'Made from about 1972'],
      ['Maker', 'Zbrojovka Brno, Czechoslovakia'],
      ['Kind', 'Electric typewriter for a computer'],
      ['Speed', 'Unknown'],
      ['Size', '0.5 x 0.4 x 0.2 m'],
    ],
    story: [
      'It looks like a typewriter, but if you press a key nothing is printed. The keys only tell the computer which letter you chose. The computer has the letters typed, and the two halves of the machine have no connection with each other. In the days before screens this was how an operator and a computer talked.',
      'In 2022 a Russian programmer, Pavel Dovgalyuk, wanted to see his Consul type again without its computer. He wired it to a small hobby circuit board and found that the timing was the hard part. If the current was too short, the letter didn’t strike, and if it was too long, it struck twice.',
      'The first line on the paper here, ДАЙ А0, comes from the operator, who is giving the computer its printer.',
    ],
  },
  gould5000: {
    short: 'Send it the job JMANDEL from the Cray’s operator station and it draws the Mandelbrot set in seconds.',
    facts: [
      ['Year', '1984, printer from 1973'],
      ['Maker', 'Gould'],
      ['Kind', 'Printer and plotter'],
      ['Resolution', '100 dots to the inch'],
      ['Size', '0.7 x 0.4 x 1.0 m'],
    ],
    story: [
      'Nothing strikes the paper in this printer. A row of fine metal points, a hundred to the inch, puts electric charge on specially coated paper wherever something should be black. The paper then passes through a liquid with toner in it, which clings to the charged spots.',
      'Everything it prints is made of dots, so a drawing is no harder for it than a page of text. The plotters of the time drew with a pen, line after line. Cray’s own manual for the X-MP lists a Gould 5000 among the equipment around the computer.',
      'What the Cray prints here comes out of the top, and you can pick it up.',
    ],
  },
  cpu_ibm3033: {
    short: 'The computer itself. MVS, which you can use at the terminal by the door, was written for machines like it.',
    facts: [
      ['Year', '1977'],
      ['Maker', 'IBM'],
      ['Kind', 'Mainframe computer'],
      ['Memory', '16 MB'],
      ['Size', '5.6 x 3.0 x 2.0 m'],
    ],
    story: [
      'In June 1977, about ten weeks after IBM had announced the 3033, the American telephone company AT&T was reported to be arranging an option on 85 of them, for more than 300 million dollars. One cost between 3.5 and 4 million. Siemens, a competitor, called it old wine in new bottles.',
      'These cabinets hold the processor and its memory. Banks, airlines and telephone companies kept such a computer in a room of its own, where only the operators saw it. Everybody else reached it from terminals, often in other buildings.',
    ],
  },
  desk_ibm3036: {
    short: 'Two operators could sit here, one running the IBM 3033 and the other looking for faults.',
    facts: [
      ['Year', '1977'],
      ['Maker', 'IBM'],
      ['Kind', 'Control desk'],
      ['Processors', 'Two, one for each screen'],
      ['Size', '2.0 x 2.3 x 1.2 m'],
    ],
    story: [
      'The IBM 3033 is started, stopped and watched from this desk. Its two screens do the same things, and if one breaks down, the other takes over. Both can be swung round, so that a single operator has them side by side.',
      'The desk could also be connected to a telephone line. An IBM engineer somewhere else could then test the computer through it while the customer’s work went on.',
    ],
  },
  pcdu_ibm3037: {
    short: 'If this cabinet stops, so does the IBM 3033: its power and its cooling water both come from here.',
    facts: [
      ['Year', '1977'],
      ['Maker', 'IBM'],
      ['Kind', 'Power and cooling unit'],
      ['Power', 'Supplied at 415 Hz'],
      ['Size', '2.5 x 0.8 x 1.8 m'],
    ],
    story: [
      'The circuits of the IBM 3033 are packed so tightly that air alone can’t keep them cool. Water runs through the computer in a closed loop, and in this cabinet it gives its heat to cold water from the building. That took more than 100 litres a minute.',
      'Water and electronics don’t mix, so the pipes inside the computer have valves that shut by themselves when somebody takes them apart.',
    ],
  },
  tape_ibm3420: {
    short: 'Three drives for big reels of tape, with their control unit on the left.',
    facts: [
      ['Year', '1970'],
      ['Maker', 'IBM'],
      ['Kind', 'Tape drives'],
      ['Speed', 'Up to 5 metres of tape a second'],
      ['Size', '3.0 x 0.7 x 1.7 m'],
    ],
    story: [
      'When a job needed a tape, a message told the operator which one, and somebody went to fetch the reel and hang it on a drive. It wasn’t always the right reel. At SLAC, a physics laboratory in California, Dave Gustavson’s job kept failing, probably in the 1970s, so he stood outside the big window of the computer room and saw the wrong tape going on. He knocked on the glass and it was put right. A week later there were curtains in the window.',
      'Under the reels, long loops of tape hang in two columns, held there by suction. The drive can start and stop the loose tape in an instant, and the heavy reels catch up afterwards.',
    ],
  },
  ctl_ibm3830: {
    short: 'It takes orders from the IBM 3033 and finds the right place on the right disk.',
    facts: [
      ['Year', '1972'],
      ['Maker', 'IBM'],
      ['Kind', 'Control unit for disk drives'],
      ['Capacity', 'Up to 32 disk drives'],
      ['Size', '1.6 x 0.8 x 1.5 m'],
    ],
    story: [
      'The floppy disk was invented for a cabinet like this. It is a small computer that runs the disk drives for the big one, and each time it’s switched on it has to be given its program again. In 1967 Alan Shugart of IBM asked an engineer, David Noble, to find a cheap way of doing that.',
      'The answer came out in 1971: a thin, bendable disk 20 centimetres across, which held as much as 3,000 punched cards. It could only be read. Disks that people could write on themselves followed soon after.',
    ],
  },
  dasd_ibm3350: {
    short: 'Four disk drives that hold about as much together as two CDs. You can see the disks through the windows.',
    facts: [
      ['Year', '1975'],
      ['Maker', 'IBM'],
      ['Kind', 'Disk drives'],
      ['Capacity', '1,270 MB in four drives'],
      ['Size', '2.3 x 0.9 x 1.2 m'],
    ],
    story: [
      'With earlier large drives an operator could lift out the stack of disks and put in another. Every change could let in dust, and a speck of it was enough to wreck a disk. In the 3350 the disks are sealed in together with the heads that read them, and they stay where they are.',
      'Customers got used to that and bought a great many. Then IBM’s next model was late, and as the factory had already planned to make fewer of these, there was nothing to send people for a while. A rival in Colorado, Storage Technology, did very well out of selling a version with twice the space.',
    ],
  },
  elea9003: {
    short: 'The cabinets are low so that the people who worked among them could see one another.',
    facts: [
      ['Year', '1959'],
      ['Maker', 'Olivetti'],
      ['Kind', 'Mainframe computer'],
      ['Speed', 'Up to 10,000 instructions a second'],
      ['Size', 'Console 1.0 x 1.1 x 1.6 m'],
    ],
    story: [
      'Olivetti was known for typewriters when it built this computer for Italian banks and factories. The engineers were led by Mario Tchou, and the designer was Ettore Sottsass, who later became famous for brightly coloured furniture.',
      'Other large computers had their cables under a raised floor. Sottsass put them in channels overhead, and gave the cabinets coloured strips to show what was inside.',
      'About forty were made. The second went to Monte dei Paschi di Siena, a bank in Tuscany. When it was out of date in the 1970s the bank gave it to a technical school in Bibbiena, a small town in the hills. A convoy of lorries brought it, and engineers from Olivetti, some of the same people who had put it together the first time, spent a few weeks setting it up again. Pupils learned computing on it for three decades. In 2018 it was still in working order, the last Elea 9003 that was.',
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
