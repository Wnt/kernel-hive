# museum-fax — facts for release notes

**What arrived (24 December 2026):** the museum has a telephone line of its own, and two
machines can fax each other over it: Magic Cap for Windows (General Magic, 1995,
`/os/magiccap`) and the office printer, an HP Color LaserJet Pro MFP M477fdw (2015,
`/os/hpm477`).

**From Magic Cap to paper:** write a postcard, address it to "HP Printer", press send.
Magic Cap dials 555-0150 with its own fax software, the printer rings, answers and prints
the card with its postmark and fax stamp.

**From the printer back:** put a document on the glass or in the feeder, press Fax, answer
No to the set-up question, dial 555-0197. Microsoft Fax in the Windows 98 under Magic Cap
answers, and the page arrives in the Inbox. (This Magic Cap could only send faxes, so
Windows does the receiving.)

**What is real about it:** nothing converts or carries the page between them. Each machine
runs its own fax program, and the two hold a real fax conversation (T.30): Magic Cap sends
at 9600 bps, the printer at 14400 bps with error correction. The exchange in the middle is
a small program that knows two telephone numbers.

**What it cannot do:** call anyone outside. It has no network connection and no outside
line; any other number is simply not connected.

**Small print:** the lower edge of the postcard is missing on paper, and the printer
reports a communication error after the page. Both are this pre-release's own: it stops
there, and hangs up when it has said that another page follows.
