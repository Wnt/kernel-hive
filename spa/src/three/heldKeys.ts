//  heldKeys — which scancode each physical key (KeyboardEvent.code) put down.
//  A keyup's e.key may have changed since the press: Shift or Ctrl let go of
//  first, another layout, a repeat that now makes another character. So a key is
//  released by what it PRESSED, never by what its release would resolve to
//  (session 6a888f3d; docs/lab/INPUT-DEBUGGING.md).

const MODIFIER = /^(Shift|Control|Alt|Meta)(Left|Right)$/;

/** What every key and pointer event says of the modifiers. */
export type ModifierEvent = Pick<PointerEvent, 'getModifierState' | 'timeStamp'>;

export interface HeldKeys {
  /** A real make. One physical key holds one scancode: a repeat that makes
   *  another one lets go of the first. */
  press(code: string, scancode: number): void;
  /** Marks a modifier a visitor's own key just pressed, for sync(). The keys drawn
   *  on a model come without a time, and no event knows of them. */
  names(code: string, event: { key: string; timeStamp?: number }): void;
  /** Releases what the key pressed; false when it holds nothing. */
  release(code: string): boolean;
  /** macOS sends no keyup for a key let go of while Command is down, so when
   *  Command comes up every other key does. One still held repeats, and is back. */
  releaseChorded(): void;
  /** A keyup can go missing altogether: the Mac's Command + Shift + 5 takes the
   *  keyboard, and Shift stayed down in the machine, where a window manager then
   *  answers no click. So a modifier that a later event says is up comes up. */
  sync(event: ModifierEvent): void;
  /** The scancode has been released by other means. */
  forget(scancode: number): void;
  clear(): void;
}

export function createHeldKeys(send: (scancode: number, down: boolean) => void): HeldKeys {
  const held = new Map<string, number>();
  const names = new Map<string, { name: string; since: number }>();
  const release = (code: string) => {
    const scancode = held.get(code);
    if (scancode == null) return false;
    held.delete(code);
    names.delete(code);
    send(scancode, false);
    return true;
  };
  const releaseChorded = () => {
    for (const code of [...held.keys()]) if (!MODIFIER.test(code)) release(code);
  };
  return {
    press(code, scancode) {
      if (held.get(code) !== scancode) release(code);
      held.set(code, scancode);
      send(scancode, true);
    },
    names(code, { key, timeStamp }) {
      if (timeStamp != null && MODIFIER.test(code)) names.set(code, { name: key, since: timeStamp });
    },
    release,
    releaseChorded,
    sync(event) {
      for (const [code, { name, since }] of [...names]) {
        // Windows takes Ctrl and Alt out of the state while AltGr is down.
        if (event.timeStamp <= since || event.getModifierState(name) || event.getModifierState('AltGraph')) continue;
        if (name === 'Meta') releaseChorded();
        release(code);
      }
    },
    forget(scancode) {
      for (const [code, sc] of held) if (sc === scancode) { held.delete(code); names.delete(code); }
    },
    clear() { held.clear(); names.clear(); },
  };
}

/** Listens for as long as one sits at the machine; returns the end of it. */
export function syncModifiers(...keys: Pick<HeldKeys, 'sync'>[]): () => void {
  const ending = new AbortController();
  const sync = (event: ModifierEvent & Event) => { if (event.isTrusted) for (const k of keys) k.sync(event); };
  for (const type of ['pointermove', 'pointerdown', 'keydown'] as const) {
    window.addEventListener?.(type, sync, { capture: true, passive: true, signal: ending.signal });
  }
  return () => ending.abort();
}
