# Cards for the eight machines without a station

Ready texts for `spa/src/museum/exhibits.ts` (`EXHIBITS`), one per model in `blender/hq/machines/`. All eight are models only:
one looks at them and takes them apart. Each has a row in `blender/hq/live_parts.json`; `<id>.sources.md` tells what the shape is
taken from and what is an estimate. "Open floor" is width x depth in metres with every part laid out, from the points of the open
model; leave a way round it besides.

| id | Year | Closed w x d x h (m) | Open floor w x d (m) | Beyond the closed outline (mm) |
|---|---|---|---|---|
| `cm2` | 1987 | 1.47 x 1.45 x 1.58 | 2.60 x 2.14 | left 552, right 578, front 690, up 259 |
| `cm5` | 1991 | 5.08 x 1.91 x 2.18 | 6.18 x 2.27 | right 1100, back 360 |
| `ibmz14` | 2017 | 1.57 x 1.86 x 2.02 | 2.50 x 3.23 | left 468, right 466, front 930, back 438 |
| `symbolics3600`, with its table and console at the right | 1983 | cabinet 0.61 x 0.87 x 1.68 | about 2.75 x 2.17, the table's share estimated | cabinet: left 1027, right 490, front 873, back 420 |
| `indigo2`, on a table, with `mon_20d11` | 1993 | 1.09 x 0.73 | about 1.41 x 1.20 of table top | computer: left 317, right 12, front 333, back 132, up 458 |
| `crayt3e` | 1995 | 2.29 x 2.92 x 1.99 | 3.97 x 3.54 | left 907, right 781, front 615 |
| `deepblue` | 1997 | 2.05 x 1.14 x 2.01 | 2.42 x 2.90 | left 169, right 200, front 1132, back 620 |
| `ibm7094`, with `cpu_ibm7094` and `tape_ibm7094` | 1962 | about 3.8 x 3.7 x 1.75 | about 4.7 x 5.2 | console: right 575, front 117, back 1123; frame 7110: left 779, right 879, front 830, back 617; tape unit 3: right 860, front 697, back 1414 |

## Texts

```ts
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
      'The model follows a 7094 in a private collection. A complete machine had more frames than the two shown here.',
    ],
  },
```

## Where the words come from

- **cm2**: year, April 1987: MIT course report on the company (courses.csail.mit.edu/6.972/TMC Corp.html). Processors, sixteen to a chip, Thiel's part, the
  form after the twelve-dimensional network: her own paper (archive.aec.at/asset/1365683) and en.wikipedia.org/wiki/Connection_Machine, which also
  names the MoMA's machine. Lamps and size: `cm2.sources.md`.
- **cm5**: announced November 1991, the last product: the same MIT report. SPARC, vector units, fat tree: en.wikipedia.org/wiki/Connection_Machine. The row: `cm5.sources.md`.
- **ibmz14**: date, cores, clock, memory: en.wikipedia.org/wiki/IBM_z14 and IBM's Redbook SG24-8450. Encryption without changes to programs: IBM's own FAQ on pervasive encryption (ibm.com/downloads/cas). Layout: `ibmz14.sources.md`.
- **symbolics3600**: brochure of July 1983 and Technical Summary of February 1983 (`symbolics3600.sources.md`). Data type bits in every word: Moon, "Architecture of the Symbolics 3600" (1985), and en.wikipedia.org/wiki/Tagged_architecture. Released in 1983, MIT, front end of the
  Connection Machines, first .com: en.wikipedia.org/wiki/Symbolics. (ed-thelen.org gives 1986 for the 3600; the maker's own brochure of 1983 settles it.)
- **indigo2**: January 1993: archive.irixnet.org/sgistuff/hardware/systems/indigo2.html. (Wikipedia says 1992.) Colours and processors: tech-pubs.net/wiki, Indigo 2.
- **crayt3e**: launched November 1995, Alpha, torus, 8 to 2,176 processors, 1,480 processors past a teraflop in 1998: en.wikipedia.org/wiki/Cray_T3E and HPE's history of Cray. Size and mcurie: `crayt3e.sources.md`.
- **ibm7094**: first installed September 1962, index registers, memory, CTSS: en.wikipedia.org/wiki/IBM_7090. Memory cycle: Computer History Museum's timeline (tcm.computerhistory.org, chapter 41). The set: `ibm7094.sources.md`.
- **deepblue**: nodes, chips: Campbell, Hoane, Hsu, "Deep Blue", Artificial Intelligence 134 (2002). Match, speed, both frames' homes: en.wikipedia.org/wiki/Deep_Blue_(chess_computer), history.com.

# Cards for the IBM 3033 machine room

Six models that stand in one room with the 3278 terminal and the 3211 printer of station `mvs38`. All six are models only. The sizes of the
closed units are IBM's; what a unit needs around it when laid out was measured from the points of its open model.

| id | Closed w x d x h (mm) | Beyond the closed outline (mm) |
|---|---|---|
| `cpu_ibm3033` | 5613 x 2965 x 1981 | left 690, right 761, front 626, up 430 |
| `desk_ibm3036`, turned by 45 degrees, with its chair | 3012 x 2149 x 1243 | left 865, right 830, front 813, back 622 |
| `pcdu_ibm3037` | 2451 x 813 x 1778 | left 813, right 813, front 834, back 834, up 328 |
| `ctl_ibm3830` | 1575 x 813 x 1524 | right 813, front 851, back 757, up 330 |
| `dasd_ibm3350` | 2286 x 851 x 1181 | right 550, front 602, back 526, up 527 |
| `tape_ibm3420` | 3048 x 749 x 1702 | front 880, back 759, up 720 |

`desk_ibm3036` has two lit pictures: `screen` takes the operator frame by its first texture coordinates, `screen_b` takes
`desk_ibm3036_activity.webp` by TEXCOORD_2.

```ts
  cpu_ibm3033: {
    short: 'The mainframe itself: seven cabinets bolted together, with a skeleton of water pipes inside.',
    facts: [
      ['Year', '1977'],
      ['Maker', 'IBM'],
      ['Memory', '16 MB, the Model U16'],
      ['Speed', 'A cycle of 57 nanoseconds'],
      ['Channels', 'Up to 16, to disks, tapes, printers and terminals'],
      ['Size', '5613 x 2965 x 1981 mm'],
    ],
    story: [
      'The terminal and the printer in this room are only the edges of the machine. This is the part that did the computing.',
      'Nothing on it blinks. The people who ran it sat at the console in front, and the cabinets themselves had only doors.',
      'IBM offered the doors in seven colours. These are blue like the disks; IBM’s own leaflet showed the machine in red. No photo of an open 3033 was found, so the inside follows IBM’s installation drawings and parts of related machines.',
    ],
  },
  desk_ibm3036: {
    short: 'The desk from which the mainframe was run: two consoles in one, so that one could take over from the other.',
    facts: [
      ['Year', '1977'],
      ['Maker', 'IBM'],
      ['Displays', 'Two, each with 25 lines of 80 characters'],
      ['Right screen', 'The operator frame, for starting and stopping the machine'],
      ['Left screen', 'The system activity frame, for how busy it is'],
      ['Size', '1975 x 2286 x 1245 mm'],
    ],
    story: [
      'Older mainframes had walls of lamps and switches. With the 3033 most of that moved on to a screen, and the operator typed instead.',
      'Each side of the desk has a small computer of its own, with a keyboard and a diskette drive. The black panel in the middle holds what still needed a real switch: the power, the clock and the red emergency pull.',
    ],
  },
  pcdu_ibm3037: {
    short: 'The mainframe’s own power station and water works.',
    facts: [
      ['Year', '1977'],
      ['Maker', 'IBM'],
      ['Left part', 'Takes in the power and hands it out'],
      ['Right part', 'Cools the water that runs through the processor'],
      ['Weight', '1290 kg'],
      ['Size', '2451 x 813 x 1778 mm'],
    ],
    story: [
      'The 3033 was cooled by water. Two pumps here sent it round the processor under the floor, and a heat exchanger gave the warmth to the building’s chilled water.',
      'The dark opening in the left end is there so that a hand can reach the emergency switch with the covers shut.',
    ],
  },
  ctl_ibm3830: {
    short: 'A small computer whose only work was to run the disks for a large one.',
    facts: [
      ['Year', '1973'],
      ['Maker', 'IBM'],
      ['Stands between', 'The processor’s channels and the 3350 disks'],
      ['Its program', 'Read from a diskette each time the power came on'],
      ['Weight', '730 kg'],
      ['Size', '1575 x 813 x 1524 mm'],
    ],
    story: [
      'A mainframe left the slow work to others. It sent this unit an order, and the unit moved the disk heads, found the record and handed the data over.',
      'Its lamps are hidden. The panel for the service engineer sits on the back of the logic gate, and one sees it only when the gate is swung out.',
    ],
  },
  dasd_ibm3350: {
    short: 'Four disk drives in a row, each with its disks sealed under a smoke-coloured cover.',
    facts: [
      ['Year', '1975'],
      ['Maker', 'IBM'],
      ['Capacity', '317.5 million bytes a drive, 1,270 million in this row'],
      ['Disks', 'Eight in each drive, 14 inches across'],
      ['Speed', '3,600 turns a minute'],
      ['Size', '2286 x 851 x 1181 mm'],
    ],
    story: [
      'On earlier drives the operator lifted the disk pack out and put another in. The disks of a 3350 stayed where they were, sealed in one unit with their heads, as in the hard disks that came after it.',
      'Lift a lid and the brown disks can be seen turning under the cover. The green key on each drive is lit when the disks are at full speed and the heads are in place.',
    ],
  },
  tape_ibm3420: {
    short: 'Three tape drives that thread their own tape, and the cabinet that controls them.',
    facts: [
      ['Year', '1973'],
      ['Maker', 'IBM'],
      ['Shown here', 'A 3803 control unit and three 3420 tape units'],
      ['Tape', 'Half an inch wide, nine tracks'],
      ['Density', '1,600 or 6,250 bytes an inch'],
      ['Size', '3048 x 749 x 1702 mm'],
    ],
    story: [
      'Tape held what did not fit on the disks: backups, archives and the files that went from one company to another.',
      'The two tall columns under the reels hold loops of tape by vacuum. The capstan can jerk the tape into motion in an instant while the heavy reels catch up.',
    ],
  },
```

Sources: `<id>.sources.md` of each model. The cycle time, the storage sizes and the number of channels are from IBM's guide GC20-1859-4, which also describes the
console, its frames and the water loop. The 3350's figures are from GA26-1638, the tape units' from GA32-0021. The year of the 3033, announced on 25 March 1977, is from
en.wikipedia.org/wiki/IBM_303X. Colours: the installation instructions 8271600 list white, rose, blue, yellow, gray, brown and green.
