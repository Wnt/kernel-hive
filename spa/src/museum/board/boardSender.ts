import type { StreamControlHandle } from '../../three/useStreamControl';
import { createDeviceSender } from '../../ui/device/deviceSender';
import type { DeviceDrawing } from '../../ui/device/deviceTypes';
import type { BoardSender } from './boardTypes';

/** A key that is held down starts over after this, and then again and again: a PC's keyboard does that itself. */
const REPEAT_AFTER_MS = 500;
const REPEAT_MS = 70;
/** A modifier that waits for its key stands this far down. */
export const WAITING = 0.45;

const LATCHES = /^(Shift|Control|Alt)(Left|Right)$/;
const ONCE = /^(Caps|Num|Scroll)Lock$|^Meta|^Pause$|^PrintScreen$/;
/** Keys that the wire knows by keysym only, or that it takes for a Mac's own by their code. */
const KEYSYMS: Record<string, number> = {
  CapsLock: 0xffe5, Pause: 0xff13,
  // Keys that no PC has, for a station whose own keymap knows their scancodes, 64 to 6e (guestQuirks.ts).
  Aux1: 0xffca, Aux2: 0xffcb, Aux3: 0xffcc, Aux4: 0xffcd, Aux5: 0xffce, Aux6: 0xe4, Aux7: 0xf6,
  Aux8: 0xe5, Aux9: 0xe6, Aux10: 0xf8, Aux11: 0x20ac,
};

/** What a key sends, if not the code that is its id; nothing, if the machine does not hear it. */
export type Codes = Record<string, string[]>;
type Wire = Pick<StreamControlHandle, 'sendKey' | 'sendKeyEvent'>;

/** What keeps the keys that are shown, and tells who shows them. */
function shown() {
  let down: ReadonlyMap<string, number> = new Map();
  const listeners = new Set<() => void>();
  return {
    snapshot: () => down,
    show(next: ReadonlyMap<string, number>) {
      down = next;
      for (const changed of listeners) changed();
    },
    subscribe(changed: () => void) {
      listeners.add(changed);
      return () => { listeners.delete(changed); };
    },
  };
}

/**
 * A PC keyboard: every key goes down and comes up where it is on the keyboard, and
 * the machine makes of it what its own layout says. Tapped by itself, Shift, Ctrl
 * or Alt stays down for the next key; a second tap lets it go. `latches` names such
 * keys of another machine, which starts a held key over by itself (`repeats`).
 */
export function pcSender(control: () => Wire | null, codes: Codes = {}, { latches = LATCHES, repeats = true }: { latches?: RegExp; repeats?: boolean } = {}): BoardSender {
  const view = shown();
  /** The keys under a finger. */
  const held = new Set<string>();
  /** Modifiers that wait for a key, or go with one that is still down. */
  const waiting = new Set<string>();
  const spent = new Set<string>();
  /** Modifiers under a finger that were waiting before, or that a key was pressed with. */
  const over = new Set<string>();
  let repeating: { id: string; timer: ReturnType<typeof setTimeout> } | null = null;

  const codesOf = (id: string) => codes[id] ?? [id];
  const send = (id: string, down: boolean) => {
    for (const code of codesOf(id)) {
      const keysym = KEYSYMS[code];
      if (keysym) control()?.sendKey(keysym, down);
      // The code in place of a character keeps it a key, whatever is printed on it.
      else control()?.sendKeyEvent({ key: code, code }, down);
    }
  };
  const show = () => view.show(new Map([...[...waiting].map((id) => [id, WAITING] as const), ...[...held].map((id) => [id, 1] as const)]));
  const stopRepeat = () => {
    if (repeating) clearTimeout(repeating.timer);
    repeating = null;
  };
  const repeat = (id: string, after: number) => {
    repeating = { id, timer: setTimeout(() => {
      send(id, true);
      repeat(id, REPEAT_MS);
    }, after) };
  };
  const drop = (ids: Iterable<string>) => {
    for (const id of [...ids]) {
      waiting.delete(id);
      spent.delete(id);
      if (!held.has(id)) send(id, false);
    }
  };

  return {
    ...view,
    codesOf,
    press(id) {
      if (held.has(id)) return;
      held.add(id);
      if (latches.test(id)) {
        if (waiting.has(id)) over.add(id);
        else send(id, true);
        waiting.delete(id);
        spent.delete(id);
        show();
        return;
      }
      stopRepeat();
      // The next key comes before the last one is up when two thumbs are quick: it gets no Shift.
      drop(spent);
      for (const one of waiting) spent.add(one);
      for (const one of held) if (latches.test(one)) over.add(one);
      send(id, true);
      if (repeats && !ONCE.test(id) && codesOf(id).length) repeat(id, REPEAT_AFTER_MS);
      show();
    },
    release(id) {
      if (!held.delete(id)) return;
      if (latches.test(id)) {
        if (over.delete(id)) send(id, false);
        else waiting.add(id);
        show();
        return;
      }
      if (repeating?.id === id) stopRepeat();
      send(id, false);
      if (![...held].some((one) => !latches.test(one))) drop(spent);
      show();
    },
    releaseAll() {
      stopRepeat();
      for (const id of new Set([...held, ...waiting])) send(id, false);
      for (const ids of [held, waiting, spent, over]) ids.clear();
      show();
    },
  };
}

/**
 * A keyboard whose keys send the character that is printed on them, as a device
 * drawing does (deviceSender.ts): for a machine that is not a PC, and gets its
 * characters through its emulator's own table. `together` names the keys that may be
 * down at the same time, for a machine with games.
 */
export function printedSender(drawing: Pick<DeviceDrawing, 'keys' | 'mods'>, control: () => Pick<StreamControlHandle, 'sendKey'> | null, gapMs?: number, together?: RegExp): BoardSender {
  const view = shown();
  const sender = createDeviceSender(drawing, control, { gapMs });
  /** Which of its two Shift keys was tapped. */
  const tapped = new Map<string, string>();
  sender.subscribe(() => {
    const { pressed, latched } = sender.snapshot();
    view.show(new Map([
      ...[...tapped].filter(([role]) => latched.has(role as never)).map(([, id]) => [id, WAITING] as const),
      ...[...pressed].map((id) => [id, 1] as const),
    ]));
  });
  return {
    ...view,
    press(id) {
      const role = drawing.mods[id];
      if (role) tapped.set(role, id);
      // One character at a time: the Shift of the last one would change the next.
      else {
        const { pressed, latched } = sender.snapshot();
        const plain = !latched.size && ![...pressed].some((one) => one in drawing.mods);
        for (const one of pressed) if (!(one in drawing.mods) && !(plain && together?.test(one) && together.test(id))) sender.release(one);
      }
      sender.press(id);
    },
    release: sender.release,
    releaseAll: sender.releaseAll,
  };
}
