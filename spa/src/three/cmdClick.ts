//  cmdClick — Command + click on a Mac is the MIDDLE button of a machine that has one.
//  A Mac's trackpad has no middle button, and on a Unix desktop that button pastes the
//  text selected last. Ctrl + click is already the right button there, and Alt + click
//  moves windows in many window managers, so Command is the one that is free.
//
//  The machine must not see Command first: a middle click with a modifier held is another
//  gesture. So its press WAITS here. A click takes it, another key sends it on ahead of
//  itself (Command + C stays a chord), and let go of alone it is a tap of the key.
//
//  Which machines: the registry's `stream.pointer.threeButton`.
import { threeButtonMouse } from '../data/threeButtonMice';
import type { HeldKeys, ModifierEvent } from './heldKeys';
import { isMacPlatform } from './composeKey';
import { codeToScancode } from './guestQuirks';

/** A machine that looks at its keyboard fifty times a second has to see a tap. */
const TAP_MS = 80;
const LEFT = 0;
const MIDDLE = 1;

export interface CmdClick {
  /** A physical key's edge, before it is sent; true when it must not be. */
  key(code: string, down: boolean, timeStamp?: number): boolean;
  /** Command's own release can go missing, as in Command + Shift + 5. A later event that
   *  says Command is up ends it here, or every click after it is the middle button. */
  sync(event: ModifierEvent): void;
  /** The button to send for this edge of `button`. */
  button(button: number, down: boolean): number;
  /** The machine was told every key is up. A button that is down still comes up as itself. */
  clear(): void;
}

export function createCmdClick(osId: string | undefined, held: Pick<HeldKeys, 'press' | 'release' | 'releaseChorded'>): CmdClick {
  /** Command keys that are down here and that the machine does not have. */
  const waiting = new Set<string>();
  /** Command keys that the machine has, sent on ahead of another key. */
  const passed = new Set<string>();
  /** A click has used the Command that is down: let go of, it is no tap. */
  let used = false;
  /** When a Command key last went down. */
  let since = 0;
  let middle = false;
  const on = threeButtonMouse(osId);
  const press = (code: string) => { const sc = codeToScancode(code); if (sc != null) held.press(code, sc); };

  return {
    key(code, down, timeStamp = 0) {
      if (!on || !isMacPlatform()) return false;
      if (code !== 'MetaLeft' && code !== 'MetaRight') {
        if (down) for (const cmd of waiting) { press(cmd); passed.add(cmd); }
        if (down) waiting.clear();
        return false;
      }
      if (down) {
        since = timeStamp;
        if (waiting.size + passed.size === 0) used = false;
        if (!passed.has(code)) waiting.add(code);
        return true;
      }
      held.releaseChorded();
      if (passed.delete(code)) held.release(code);
      else if (waiting.delete(code) && !used) {
        press(code);
        window.setTimeout(() => held.release(code), TAP_MS);
      }
      return true;
    },
    sync(event) {
      if (waiting.size + passed.size === 0 || event.timeStamp <= since || event.getModifierState('Meta')) return;
      held.releaseChorded();
      for (const cmd of passed) held.release(cmd);
      waiting.clear();
      passed.clear();
    },
    button(button, down) {
      if (button !== LEFT) return button;
      if (down) {
        for (const cmd of passed) { held.release(cmd); waiting.add(cmd); }
        passed.clear();
        middle = waiting.size > 0;
        used ||= middle;
        return middle ? MIDDLE : LEFT;
      }
      const was = middle;
      middle = false;
      return was ? MIDDLE : LEFT;
    },
    clear() { waiting.clear(); passed.clear(); },
  };
}
