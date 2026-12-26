import type { StreamControlHandle } from '../three/useStreamControl';

const F5 = 0xffc2;
/** The keys that a station's program takes for the buttons on the model of its machine. */
const KEYS: Record<string, Record<string, number>> = {
  besm6: { button_generator: F5, button_reset: F5 + 1, button_request: F5 + 2 },
};
const HOLD_MS = 80;

/** Presses in the machine the button that was pressed on its model, if it has it. */
export function pressButton(station: string, part: string, control: Pick<StreamControlHandle, 'sendKey'> | null) {
  const key = KEYS[station]?.[part];
  if (!key || !control) return;
  control.sendKey(key, true);
  window.setTimeout(() => control.sendKey(key, false), HOLD_MS);
}
