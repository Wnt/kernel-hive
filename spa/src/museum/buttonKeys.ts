import type { StreamControlHandle } from '../three/useStreamControl';

const [F1, F5] = [0xffbe, 0xffc2];
const row = (name: string, first: number, last: number) => Array.from({ length: last - first + 1 }, (_, i) => `${name}_${first + i}`);
/** The switches and levers of the PDP-1's console, in the order of scripts/pdp1/src/pdp1view.c (onswitch). */
const PDP1 = [
  'lever_extend', ...row('lever_ad', 2, 17), ...row('lever_tw', 0, 17), 'power', 'lever_single_step', 'lever_single_inst', ...row('lever_sense', 1, 6),
  ...['start', 'stop', 'continue', 'examine', 'deposit', 'read_in'].map((name) => `button_${name}`),
];
/** The keys that a station's program takes for the buttons on the model of its machine, one after the other. */
const KEYS: Record<string, Record<string, number[]>> = {
  besm6: { button_generator: [F5], button_reset: [F5 + 1], button_request: [F5 + 2] },
  decos: { button_pack_rt11: [F5], button_pack_rsx11m: [F5 + 1], button_pack_rstse: [F5 + 2] },
  // A switch is two of the keys F5 to F12, the digits of its number to the base of 8.
  pdp1: {
    ...Object.fromEntries(PDP1.map((name, n) => [name, [F5 + Math.floor(n / 8), F5 + (n % 8)]])),
    ...Object.fromEntries(row('button_tape', 1, 4).map((name, n) => [name, [F1 + n]])),
  },
};
/** What holds a program: another one is put in the machine by a click on it. */
const PROGRAM = /^button_(pack|tape)_/;
const HOLD_MS = 80;
/** When the keys of the last press are done: those of two must not mix. */
let free = 0;

/** Whether that part of a machine's model puts another program in the machine. */
export const holdsProgram = (station: string, part: string) => PROGRAM.test(part) && KEYS[station]?.[part] !== undefined;

/** Presses in the machine the button that was pressed on its model, if it has it. */
export function pressButton(station: string, part: string, control: Pick<StreamControlHandle, 'sendKey'> | null) {
  const keys = KEYS[station]?.[part];
  if (!keys || !control) return;
  const now = Date.now();
  const from = Math.max(free, now) - now;
  free = now + from + keys.length * 2 * HOLD_MS;
  keys.forEach((key, i) => {
    const at = from + i * 2 * HOLD_MS;
    if (at) setTimeout(() => control.sendKey(key, true), at);
    else control.sendKey(key, true);
    setTimeout(() => control.sendKey(key, false), at + HOLD_MS);
  });
}
