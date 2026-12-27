import type { StreamControlHandle } from '../three/useStreamControl';
import { WAITING } from './board/boardSender';
import type { Board, BoardSender } from './board/boardTypes';
import type { KeyedHall, ModelKeys } from './modelKeys';

/** A press this near a key is meant for it, in millimetres: more than there is between two of them. */
const SLACK = 2.5;
/** What a key of one's own is on keyboards that have other names for theirs. */
const NAMES: Record<string, string[]> = {
  Enter: ['return', 'enter'], Backspace: ['del', 'back'], Delete: ['del'], Tab: ['tab'], Escape: ['esc', 'stop'], Minus: ['minus'], Equal: ['equals', 'plus'],
  Semicolon: ['semicolon'], Quote: ['quote', 'colon'], Comma: ['comma'], Period: ['period', 'point'], Slash: ['slash'], BracketLeft: ['bracket.l', 'at'],
  BracketRight: ['bracket.r', 'asterisk'], ShiftLeft: ['shift.l'], ShiftRight: ['shift.r'], ControlLeft: ['ctrl'], ControlRight: ['ctrl.r'], CapsLock: ['lock', 'caps'],
  AltLeft: ['cbm', 'option', 'alt'], AltRight: ['option.right'], Home: ['home'], ArrowUp: ['a.up'], ArrowDown: ['a.down', 'down'], ArrowLeft: ['a.left'], ArrowRight: ['a.right', 'right'],
};

/** What a seat asks of the keys on a model (seatInput.ts). */
export type SeatKeys = Pick<ModelKeys, 'pointer' | 'at' | 'onCase' | 'chord' | 'zooming' | 'down' | 'move' | 'up' | 'typed' | 'drop' | 'letGo'>;
type Point = Parameters<ModelKeys['down']>[0];

/** Which key of a board goes down with each of a visitor's own. */
export function shownBy({ full: { keys } }: Board, { codesOf }: BoardSender): (code: string) => string | null {
  const ids = new Set(keys.map(({ id }) => id));
  const sends = (id: string, code: string) => {
    const codes = codesOf?.(id) ?? [id];
    return codes.length === 1 && codes[0] === code;
  };
  return (code) => {
    if (ids.has(code) && sends(code, code)) return code;
    // Of two that do the same, the one that has not a name of its own among the visitor's keys.
    const same = codesOf && keys.find(({ id }) => sends(id, code) && !/^Numpad/.test(id));
    return same?.id ?? (ids.has(code) && !codesOf ? code : NAMES[code]?.find((id) => ids.has(id))) ?? null;
  };
}

/**
 * The keyboard of an ordinary computer, pressed on its model with the mouse: what a key
 * does is what it does on the page's drawing of the same keyboard (./board). Shift and
 * its like wait for the next key when they are clicked. Fingers are too large for such
 * keys, and get that drawing instead.
 */
export class BoardKeys implements SeatKeys {
  readonly pointer = true;
  readonly zooming = false;
  private sender: BoardSender;
  private shown: (code: string) => string | null;
  private typing = new Map<string, string>();
  private held: { pointerId: number; id: string } | null = null;

  constructor(board: Board, private hall: KeyedHall, control: () => StreamControlHandle | null) {
    this.sender = board.sender(control);
    this.shown = shownBy(board, this.sender);
    this.sender.subscribe(() => this.show());
  }

  private show() {
    const wanted = new Map(this.sender.snapshot());
    for (const id of this.typing.values()) wanted.set(id, 1);
    this.hall.keys.press(wanted, new Set());
  }

  at({ clientX, clientY, pointerType }: Point) {
    return pointerType === 'touch' ? null : this.hall.keys.at(this.hall.rayAt([clientX, clientY]), SLACK);
  }

  onCase({ clientX, clientY, pointerType }: Point) {
    return pointerType !== 'touch' && this.hall.keys.touches(this.hall.rayAt([clientX, clientY]));
  }

  chord() { return false; }
  move() { return false; }

  down(event: Point) {
    if (event.button !== 0 || this.held) return false;
    const id = this.at(event);
    if (!id) return false;
    this.held = { pointerId: event.pointerId, id };
    this.sender.press(id);
    return true;
  }

  up({ pointerId }: Pick<Point, 'pointerId'>) {
    if (this.held?.pointerId !== pointerId) return false;
    this.drop();
    return true;
  }

  typed(code: string, down: boolean) {
    if (down) {
      const id = this.shown(code);
      if (!id || this.typing.has(code)) return;
      this.typing.set(code, id);
    } else {
      this.typing.delete(code);
      // A Shift that was clicked before goes with the key that was typed, and is over with it. A Mac does not say
      // what is let go of while Command is down.
      if (code.startsWith('Meta')) this.typing.clear();
      const waits = [...this.sender.snapshot().values()].includes(WAITING);
      if (waits && !this.held && !/^(Shift|Control|Alt|Meta)/.test(code)) this.sender.releaseAll();
    }
    this.show();
  }

  drop() {
    const { held } = this;
    this.held = null;
    if (held) this.sender.release(held.id);
  }

  letGo() {
    this.held = null;
    this.typing.clear();
    this.sender.releaseAll();
    this.show();
  }
}
