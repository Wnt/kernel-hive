const PRESSES = ['pointerdown', 'pointerup', 'keydown'] as const;

/** Calls `press` whenever something is pressed, and at once if something was: browsers start sound only then.
 *  Returns what ends it. */
export function onPress(press: () => void): () => void {
  if (navigator.userActivation?.hasBeenActive) press();
  PRESSES.forEach((name) => window.addEventListener(name, press, { capture: true, passive: true }));
  return () => PRESSES.forEach((name) => window.removeEventListener(name, press, { capture: true }));
}
