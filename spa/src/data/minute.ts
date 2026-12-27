// What an open page asks once a minute, it asks at one moment: a page that only stands open then needs
// a connection for some seconds of the minute, and the edge has room for more pages at once
// (docs/PUBLIC-GALLERY.md "What a crowd costs").

const MINUTE_MS = 60_000;
const asked = new Set<() => void>();
let timer: ReturnType<typeof setTimeout> | undefined;

function next() {
  // Not quite even, so that pages opened together do not keep asking together.
  timer = setTimeout(() => {
    next();
    for (const ask of asked) ask();
  }, MINUTE_MS * (0.9 + 0.2 * Math.random()));
}

/** Runs `ask` about once a minute, together with everyone else's; returns what ends it. */
export function onMinute(ask: () => void): () => void {
  asked.add(ask);
  if (timer === undefined) next();
  return () => {
    asked.delete(ask);
    if (asked.size > 0) return;
    clearTimeout(timer);
    timer = undefined;
  };
}
