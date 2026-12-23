//  heldKeys — which scancode each physical key (KeyboardEvent.code) put down.
//  A keyup's e.key may have changed since the press: Shift or Ctrl let go of
//  first, another layout, a repeat that now makes another character. So a key is
//  released by what it PRESSED, never by what its release would resolve to
//  (session 6a888f3d; docs/lab/INPUT-DEBUGGING.md).

const MODIFIER = /^(Shift|Control|Alt|Meta)(Left|Right)$/;

export interface HeldKeys {
  /** A real make. One physical key holds one scancode: a repeat that makes
   *  another one lets go of the first. */
  press(code: string, scancode: number): void;
  /** Releases what the key pressed; false when it holds nothing. */
  release(code: string): boolean;
  /** macOS sends no keyup for a key let go of while Command is down, so when
   *  Command comes up every other key does. One still held repeats, and is back. */
  releaseChorded(): void;
  /** The scancode has been released by other means. */
  forget(scancode: number): void;
  clear(): void;
}

export function createHeldKeys(send: (scancode: number, down: boolean) => void): HeldKeys {
  const held = new Map<string, number>();
  const release = (code: string) => {
    const scancode = held.get(code);
    if (scancode == null) return false;
    held.delete(code);
    send(scancode, false);
    return true;
  };
  return {
    press(code, scancode) {
      if (held.get(code) !== scancode) release(code);
      held.set(code, scancode);
      send(scancode, true);
    },
    release,
    releaseChorded() {
      for (const code of [...held.keys()]) if (!MODIFIER.test(code)) release(code);
    },
    forget(scancode) {
      for (const [code, sc] of held) if (sc === scancode) held.delete(code);
    },
    clear: () => held.clear(),
  };
}
