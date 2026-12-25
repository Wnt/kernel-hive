// Drives the ident that plays while the hall comes. Its picture and its movements
// are in index.html, where it starts before any of this is there: the cursor writes
// KERNEL by itself. The letters of HIVE say how far the hall has come, and when it
// stands ready the cursor slides back to be the I and the hall shows through.
declare global {
  interface Window { __kernelHiveIntro?: HTMLElement }
}

/** How much of the hall has to be there for H, V and E. */
const LETTERS = [0.3, 0.6, 0.88];
const TYPING_MS = 130;
/** The last fade in index.html. */
const GONE_MS = 700;

let intro: HTMLElement | null = null;
let share = 0;
/** KERNEL is written, so the cursor is free. */
let free = false;
let timer = 0;

function type() {
  timer = 0;
  if (!intro || !free) return;
  const typed = Number(intro.dataset.typed ?? 0);
  intro.dataset.typed = String(typed);
  intro.style.setProperty('--way', String(0.12 + 0.88 * share));
  if (typed >= LETTERS.length || share < LETTERS[typed]) return;
  intro.dataset.typed = String(typed + 1);
  timer = window.setTimeout(type, TYPING_MS);
}

export function showIntro() {
  const there = document.getElementById('intro');
  if (there && there === intro && !there.classList.contains('is-open')) return;
  if (there?.classList.contains('is-open')) there.remove();
  const shown = document.getElementById('intro') ?? window.__kernelHiveIntro?.cloneNode(true) as HTMLElement | undefined;
  if (!shown) return; // hall-preview has none
  if (!shown.isConnected) document.body.prepend(shown);
  window.clearTimeout(timer);
  [intro, share, free, timer] = [shown, 0, false, 0];
  const cursor = shown.querySelector('.stand > .word > b')!;
  void Promise.allSettled(cursor.getAnimations().map(({ finished }) => finished)).then(() => {
    if (intro !== shown) return;
    free = true;
    type();
  });
}

/** So much of the hall is there, from 0 to 1. */
export function advanceIntro(now: number) {
  if (now < share + 0.01) return;
  share = Math.min(1, now);
  if (!timer) type();
}

/** The hall stands ready behind it. Nobody waits for the rest of the name to be written. */
export function openIntro() {
  if (!intro) return;
  const leaving = intro;
  intro = null;
  window.clearTimeout(timer);
  leaving.dataset.typed = String(LETTERS.length);
  leaving.classList.add('is-open');
  window.setTimeout(() => leaving.remove(), GONE_MS);
}

/** Something else than the hall is shown instead. */
export function dropIntro() {
  window.clearTimeout(timer);
  intro = null;
  document.getElementById('intro')?.remove();
}
