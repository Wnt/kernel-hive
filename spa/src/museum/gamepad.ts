import { useSyncExternalStore } from 'react';
import type { Hall } from './hall/engine';
import type { Asked } from './input';

/** Asks the machine in use to let its visitor get up. Whoever does so prevents the default; else it is for Escape. */
export const STEP_BACK = 'museum-step-back';

/** The standard layout: the lower button uses, the right one goes back; a trigger or the left stick pressed in runs. */
const USE = 0;
const BACK = 1;
const RUN = [6, 7, 10];
/** A stick that nobody touches seldom stands quite in the middle. */
const REST = 0.15;
/** How fast a stick at its rim turns the head, in radians a second, and a machine in parts, in pixels of a drag. */
const TURN = 2.8;
const ORBIT = 420;
/** After a pause the head does not jump. */
const LONGEST = 0.1;

// Whether one aims with a gamepad, so with the middle of the picture, or with the mouse again.
let inHand = false;
const watching = new Set<() => void>();
function take(now: boolean) {
  if (inHand === now) return;
  inHand = now;
  for (const tell of watching) tell();
}
const watch = (tell: () => void) => {
  watching.add(tell);
  return () => { watching.delete(tell); };
};
export const useGamepadInHand = () => useSyncExternalStore(watch, () => inHand);

/** How far a stick is pulled, 1 at most, from where its rest ends. */
export function pull(x = 0, y = 0): [number, number] {
  const far = Math.hypot(x, y);
  if (far <= REST) return [0, 0];
  const share = Math.min(1, (far - REST) / (1 - REST)) / far;
  return [x * share, y * share];
}

/** Other layouts have a trigger where these have a stick, and the head would turn for ever. */
const pads = () => (navigator.getGamepads?.() ?? []).filter((pad): pad is Gamepad => pad !== null && pad.connected && pad.mapping === 'standard');

/** Escape, for whatever is open: each page and each machine knows what to do with it. */
function escape() {
  for (const type of ['keydown', 'keyup']) {
    document.body.dispatchEvent(new KeyboardEvent(type, { key: 'Escape', code: 'Escape', bubbles: true, cancelable: true }));
  }
}

/**
 * A gamepad in the hall: the left stick walks and the right one looks round, or turns a
 * machine in parts. One button uses what is in the middle of the picture, another gets up
 * or closes what is open. It needs no captured mouse, and leaves one as it is.
 */
export function listenToGamepad(hall: Hall, ask: () => Asked): () => void {
  const ending = new AbortController();
  const { signal } = ending;
  let next = 0;
  let before = 0;
  let walks = false;
  let down = new Set<number>();

  const stand = () => {
    if (walks) hall.push({ ahead: 0, right: 0, run: false });
    walks = false;
  };
  const open = () => {
    const page = ask();
    if (page.seated || page.apart || page.reading || hall.away) return;
    hall.pointer = null;
    const thing = hall.aimed();
    if (thing) page.open(thing);
  };
  const back = () => {
    // With the mouse captured nothing is open, and Escape would let go of it.
    if (document.pointerLockElement) return;
    if (ask().seated && !window.dispatchEvent(new Event(STEP_BACK, { cancelable: true }))) return;
    escape();
  };
  const frame = (now: number) => {
    const all = pads();
    if (!all.length) { next = 0; down.clear(); stand(); return; }
    next = requestAnimationFrame(frame);
    const dt = Math.min(LONGEST, (now - before) / 1000);
    before = now;
    const was = down;
    down = new Set(all.flatMap(({ buttons }) => buttons.flatMap(({ pressed }, i) => (pressed ? [i] : []))));
    // It is for the window one uses. What is held down there is not pressed anew here.
    if (document.hidden || !document.hasFocus()) { stand(); return; }
    const stick = (x: number) => all.map(({ axes }) => pull(axes[x], axes[x + 1])).find(([a, b]) => a || b) ?? [0, 0];
    const [right, behind] = stick(0);
    const [dx, dy] = stick(2);
    const pressed = (button: number) => down.has(button) && !was.has(button);
    if (right || behind || dx || dy || pressed(USE) || pressed(BACK)) take(true);

    const page = ask();
    const busy = page.seated || page.apart || page.reading;
    if (!busy && (right || behind || dx || dy)) hall.pointer = null;
    if (!busy && (right || behind)) {
      walks = true;
      hall.push({ ahead: -behind, right, run: RUN.some((button) => down.has(button)) });
    } else stand();
    if (dx || dy) {
      // Finer near the middle, where one aims.
      const by = Math.hypot(dx, dy) * dt;
      if (page.apart) hall.bench.orbit(dx * by * ORBIT, dy * by * ORBIT);
      else if (!busy) hall.aim(dx * by, dy * by, TURN);
    }
    if (pressed(BACK)) back();
    else if (pressed(USE)) open();
  };
  const start = () => {
    if (next || !pads().length) return;
    before = performance.now();
    // Whatever brought the visitor here may still be held down.
    down = new Set(pads().flatMap(({ buttons }) => buttons.flatMap(({ pressed }, i) => (pressed ? [i] : []))));
    next = requestAnimationFrame(frame);
  };
  window.addEventListener('gamepadconnected', start, { signal });
  window.addEventListener('pointermove', ({ movementX, movementY }) => { if (movementX || movementY) take(false); }, { signal });
  start();
  return () => {
    ending.abort();
    cancelAnimationFrame(next);
    stand();
    take(false);
  };
}
