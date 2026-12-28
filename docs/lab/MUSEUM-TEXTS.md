# Writing the museum's texts

For everything a visitor reads: the exhibit notes (`registry/posters/<id>.md`), the cards in the hall
(`museum.blurb` in `registry/stations/<id>.json`, and `spa/src/museum/exhibits.ts`), `/about`, captions, menus and
messages. Paper guides have their own rules in [`PAPER-GUIDES.md`](PAPER-GUIDES.md).

The reader is curious, knows little about computers of that time, has the machine in front of them and will read
for a minute. Our texts are written with a language model, and they must not read like it: a reader who
notices the manner stops reading the words. We do not pretend otherwise. Never invent a writer, a memory,
a feeling or a visitor.

## The top of an exhibit note

Title, subtitle and a few facts, for a glance. `scripts/poster_registry.py` refuses a note that breaks these.

| Part | What it is | At most |
|---|---|---|
| `title` | The name of the machine, or of the system when that is what one comes for | 40 characters |
| `subtitle` | `year · maker`, nothing else | 45 characters |
| `facts` | Rows from this list, in this order, those that say something: Machine, Processor, Memory, System, Programs, Web browser | 5 rows, 45 characters each |

- A fact is a name or a number: "Motorola 68030, 25 MHz". No sentence, dash, arrow, bracket or explanation.
- What the machine lacks has no row. "None, the web came later" is not a fact about it.
- **Machine** only when the title is the system's name. **System** only when the title is the machine's.
- **Programs** names at most three, and only such as a visitor can open here.
- Family trees, versions and price go in the text, if anywhere.

## A card in the hall

One or two sentences, 155 characters together, no dash. The card has the year and the name above them already.
Say what this machine was for, or what one can do with it now.

## The story

- 150 to 350 words, no headings. A long one may have a heading when a reader would look for that part.
- Begin with what the thing is, in a sentence of at most 20 words.
- Collect the facts first, from sources, and write from those. Do not reword the old text: its manner comes along.
- Choose three or four things worth telling to a friend, and leave the rest out. Good ones are about people,
  money, time, a mishap, or something that can be seen on the screen.
- Let the machine decide the order. Two notes that open or end the same way are one too many.
- End when the last fact is told.
- Backticks and other code marks are not drawn on the page: they would show as they are.
- A word from inside computing is explained in passing or avoided.
- What to press is on the paper guide. The note may explain what one sees and why it is slow.
- Say so when we do not know, or when something does not work here.

## What gives a model away

Not single words but habits. One in a text may stand; two are a reason to write it again.

- **A verdict in place of a fact.** changed everything, a landmark, influential, remarkable, pivotal, iconic, "is a
  lesson in". Tell what happened, and the reader will judge.
- **Denying what nobody said.** "not X but Y", "not just X", "X rather than Y", "it was never about X".
- **The neat last line** that sums a paragraph up or turns it round.
- **Pairs and threes** put there for the rhythm: "late, enormous and beautiful".
- **The dash** that brings in an aside. Use a full stop or a comma, or leave the aside out.
- **A clause hung on the end**: ", making it…", ", showing how…".
- **The same frame every time**: Origins, Significance, What you're looking at, Legacy.
- **Things that act like people**: the interface teaches, the design argues, constraints reveal.
- **"The result was", "What made X X was", "That is why", "None of this"** as joints between paragraphs.
- **Everything explained.** A person leaves something out.

The opposite is no better: a row of short, equal sentences reads like a schoolbook. Join what belongs together,
and let one sentence be long when it has much to carry.

## Facts

Every date, number, name and quotation has been read in a source during the writing: a manual, a price list, an
advertisement, the maker's or a museum's page, before an encyclopedia. What Wikipedia itself marks as needing a citation is
not used without another source. List the sources, one for each claim, in `registry/posters/sources/<id>.md`, which
no visitor sees. A claim of the old text that no source is found for is dropped.

## Before it goes out

1. Two readers who do not know where the text comes from: one looks for formulas and advertising, one plays a
   tired visitor. Each gets a handful of texts at once, among them one from another museum.
2. Mend what they quote and ask new readers, until little is found.
3. Read it against the machine's picture: is everything the text says is on the screen there?
