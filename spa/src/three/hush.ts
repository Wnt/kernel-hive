// One switch for every sound of the page. Whoever makes a sound asks `isHushed` and hears of a change by `onHush`.

const listeners = new Set<() => void>();
let hushed = false;

export const isHushed = () => hushed;

export function hush(next: boolean) {
  if (next === hushed) return;
  hushed = next;
  listeners.forEach((listener) => listener());
}

/** Returns what ends it. */
export function onHush(listener: () => void): () => void {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}
