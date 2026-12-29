# Writing a paper guide

A paper guide lies beside a machine in the 3D hall. The reader has never seen the machine,
may never have seen anything like it, and is standing up. Each guide is
`spa/src/museum/manuals/<station>.json`; `hall/manualPage.ts` draws it.

## Which machines have one

Only those whose system is odd or hard for a visitor of today: a prompt, a home computer, a desktop with ways of its own.
A system that works as people expect, such as Mac OS X or Windows from 95 on, has no paper on its desk. Anything a visitor
would not find there alone, such as how to send a fax, is told in a sentence or two of the exhibit note.
To take a guide away, delete its file and its rows in `spa/src/museum/manualSpots.json`.

## The shape

**Page 1** says how one talks to this machine, and then lets the reader succeed at one small thing.

1. `heading`: always **What you see**.
2. One `p` of about 25 words, at most 40: what is on the screen right now, and how one gives this machine
   an order (type a line and press Enter; click a picture; fill in a form).
3. A `task` and its steps: the smallest thing that gives a visible answer, in under a minute.
4. A `note` that begins **Stuck?** and tells one way out that always works. It is the only place for it.

**Every other page** is one task and nothing else.

1. `heading`: what the reader will have done, beginning with a verb. "Write a letter and print it",
   not "Bravo and Draw", "The verbs" or "Ready".
2. Each page stands by itself. If the task does not begin at the start screen, the first step or one short `p`
   says how to get there, in so many keys and clicks: "No sheet? Click {Blank Document} and press {F7}." No page
   sends the reader to another one, neither "as on page 1" nor "page 4 brings it back".
3. `steps`: about four. One step is one action, in at most 18 words. Not five actions behind one number.
4. `done`: how one knows that it worked. What is on the screen, or on which printer the paper is.
5. `type` for lines to type in, exactly as typed. At most 7 lines.
6. A `note` only for a thing that will surprise the reader: a wait of half a minute, a key to hold.

A page about the telephone exchange (a fax) has `"line": true` beside its heading and comes last: a visitor who is
not signed in uses a copy without a telephone line and does not get that page. No other page may speak of it.

Three to five pages: the machine's best things first. A list of everything it can do is left out,
and so is the history: the card beside the machine tells that.

`keys` is for keys that the steps on the same page use and whose names or places differ from the reader's
keyboard. A key that no step uses is not in the guide.

## What the hand does stands out

Every order and every key has a mark in the text, and the paper draws it in a box of its own:

- `` `...` `` round what one types: ``Type `cal 9 1752` and press {Enter}.``
- `{...}` round what one presses or clicks and that has a name: a key (`{Enter}`, `{Ctrl} and press {C}`), a button of
  the machine, a word on the screen (`Click {File}, then {Print}.`).

The marks work in `p`, `task`, `steps`, `done`, `note` and in the second column of `keys`. Lines of `type` and the first
column of `keys` stand out by themselves and have none, nor have headings. Full stops and commas stay outside. What has
no name ("a number beside the gap") and what the screen only shows ("READY comes back") is not marked.

## The words

- Write what the hand does and what the eye then sees: "Press F7. The folder opens."
- Quote a label as it stands on the screen, in the same capitals. Do not name a thing the screen does not name.
- Say where a thing is when it is small or one of many: "at the top right".
- No word from inside the machine: not session, prompt, shell, buffer, command panel, dialog, mount.
  When one cannot do without it, the sentence explains it: "A file is called a data set here."
- Say what a wait looks like and how long it lasts, and where silence is the right answer.
- `done` tells of what is there at the end, not of something that passed two steps ago.
- Where a mistyped line gives an odd answer, say what it looks like and what to do.
- Name keys as on the reader's own keyboard, and the machine's name for it when its key can be pressed
  in the hall: "Press F7, the OPEN key on the machine's own keyboard."
- Say "Type HELLO and press Enter" in one step. A letter to press without Enter is "Press M".
- Never Ctrl+W, Ctrl+N or Ctrl+T, nor Alt+F4: the reader's browser takes them first and closes the hall or opens a window.
- A warning stands before the step it is about. Words after the steps are read when it is too late.
- When a program asks, quote its question beside the answer: "At LEFT MARGIN? type 4 and press Enter."
- To change one number of a line with several, name it: "with another number in place of 220".
- Punctuation to press is named as a key: "press the / key, then S".
- The hall has no reset button: it stands on the station's own page only. A page never tells to use it. Where a
  program has no way out, the page comes last and says so first: "Do this page last: we found no way back from it."
- British or American spelling as in the file already; short sentences; no jokes that stand in the way.

## Trying it

Every step is done on the machine, in the order of the paper, from its start state:

    scripts/dev/guide-try.sh star --reset                    # back to the start state
    scripts/dev/guide-try.sh star start                      # its picture
    scripts/dev/guide-try.sh star 1 click 1010 805 key f7    # a step, and the picture after it

A visitor's mouse travels before it clicks, and some old systems miss a press that comes in the same instant as
the pointer: `move 300 300 pause 400 click 383 62`. A slow machine wants a `pause 3000` after the key as well.

It refuses a machine with a visitor on it and does one thing at a time. Reset the machine when
you are done. A step that cannot be tried is not printed.

    NODE_PATH=<dir with @napi-rs/canvas> node scripts/dev/guide-render.mjs <out dir> star

draws the pages without a browser and fails when a page has so many words that its letters
come out small: 34 at least, and 40 on the first page, the one everybody reads. The largest is 42.
Beside a machine in use a page is about 450 pixels wide, so this matters.
`spa/src/museum/manuals.test.ts` keeps the limits above, and `manualMarks.test.ts` the marks and the rule that
no page sends the reader to another.

## The review

Somebody who did not write the guide and has not read this machine's documents plays the visitor. They
get the drawn pages and the picture of the start state, and nothing else, and follow the words to the letter.
They write down each place where they

- had to guess, or could have done two different things,
- met a word they did not know,
- could not tell whether the step had worked,
- found the screen different from the paper.

Every finding is mended on the paper, not explained to the reviewer, and the guide goes round again until
there are none.
