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
| `facts` | The seven rows below, all of them and in this order, for every machine | 45 characters each |

| Row | What it says | Example |
|---|---|---|
| Year | The year of the machine or of the system shown | 1988 |
| Family | What it belongs to, in words a visitor understands | Apollo Domain workstations |
| Processor | Its name, and the speed if known | Motorola 68030, 25 MHz |
| Memory | An amount | 16 MB |
| System | Name and version | Domain/OS SR10.4.1 |
| Programs | At most three that a visitor can open here | geoWrite, geoPaint, calculator |
| Web browser | Its name, or only "None" | None |

The page itself puts an eighth, **Machine**, first when the hall knows which hardware stands there.

- A fact is a name or a number. No sentence, dash, arrow, bracket or explanation.
- "None, the web came later" is an explanation. "None" is enough.
- A program is named in one row only. **System** holds the operating system and nothing that runs on it, **Programs** holds
  what one opens on it, and a browser is only in **Web browser**.
- Family trees, version histories and prices go in the text, if anywhere.

## A card in the hall

One or two sentences, 155 characters together, no dash. The card has the year and the name above them already.
Say what this machine was for, or what one can do with it now.

## The story

- 150 to 300 words, no headings. A long one may have a heading when a reader would look for that part.
- Settle first, in one sentence, what you would tell a friend about this machine. That decides where the text begins and
  what is left out: a night at General Motors, half a minute's wait for a word processor, one computer shared in shifts.
- Say early what the thing is, in passing if need be. A name nobody has explained yet stops the reader.
- Tell a few things at length. Many short facts in a row are a list, however well each is put.
- Take out every sentence nobody would miss: what the picture or its caption shows already, what was said a line
  earlier, a lead-in such as "People did use it". Then look once more.
- Good material is about people, money, time, a mishap, or something that can be seen on the screen.
- Let the machine decide the order. Two notes that open or end the same way are one too many.
- End when the last fact is told.
- A word from inside computing is explained in passing or avoided. A number needs something to hold it against.
- Backticks and other code marks are not drawn on the page: they would show as they are.
- What to press is on the paper guide. A familiar system has none, and its note may say in a sentence or two how to do
  what is hard to find, such as sending a fax. Otherwise the note may explain what one sees and why it is slow.
- Say so when we do not know, or when something does not work here.

## Pages about the museum, such as /about

What the visitor needs to know or we have to say, once, in the fewest words. No reasons, no reassurance, no lists of
examples. `/about` is under 200 words; its promises (nothing out of the machines, what is counted, 400 days, the contact
for rights holders) must stay true and may be shortened but not dropped.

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

Look at the texts side by side as well, for that is where most of it shows: the same skeleton (anecdote, company and date,
what to do here), a dry closing line in each, the phone as the measure of everything, "and" or "so" as the only joint.

The other fault of ours is English that sounds translated: "the manual of 1983" for "the 1983 manual", "the museum has not
got it to work", "at its foot", "the system of IBM's large computers". Use the possessive and the contraction, and say it aloud.

The opposite is no better: a row of short, equal sentences reads like a schoolbook. Join what belongs together,
and let one sentence be long when it has much to carry.

## Facts

Every date, number, name and quotation has been read in a source during the writing: a manual, a price list, an
advertisement, the maker's or a museum's page, before an encyclopedia. What Wikipedia itself marks as needing a citation is
not used without another source. List the sources, one for each claim, in `registry/posters/sources/<id>.md`, which
no visitor sees. A claim of the old text that no source is found for is dropped.

## How to write one

1. Collect the facts with their sources into a list. Write from the list and never from the old text: its manner comes along.
2. Read a page of prose by people, for its ease and not its words. The Computer History Museum's labels are good for this.
3. Write two or three drafts apart from each other, each with its own way in (a person, the screen, an event). Different
   agents that see only the list are best. Take the best one, and what is better in the others.
4. Ask of the draft what still sounds like a machine, and mend it by thinking again what you wanted to say. Swapping words
   does not help.

The steps come from the public guides `humanizer`, `stop-slop` and `avoid-ai-writing`, and from Chakrabarty and others,
"Can AI writing be salvaged?" (CHI 2025), read in December 2026. Their word lists were of little use to us.

## Before it goes out

1. Two readers who do not know where the text comes from: one an English editor, one a tired visitor. Each gets a handful of
   texts at once, among them one by people, from another museum. Aim at no more marks than that one gets.
2. A third checks each claim against its source. In the samples this found more than the readers did: a story gets rounder
   every time it is rewritten.
3. Mend, and ask new readers, until little is found.
4. Read it against the machine's picture: is everything the text says is on the screen there?
