import type { Ray } from 'three';
import { isMacPlatform } from '../three/composeKey';
import type { StreamControlHandle } from '../three/useStreamControl';
import { deviceDrawingFor } from '../ui/device/deviceRegistry';
import { createDeviceSender } from '../ui/device/deviceSender';
import type { DeviceDrawing, ModRole } from '../ui/device/deviceTypes';
import { hapticTap } from '../ui/keyboard/haptics';
import { boardFor } from './board';
import { BoardKeys, type SeatKeys } from './boardKeys';
import { LATCHED } from './hall/keybed';

/** A finger presses this late. Two that come down closer together may also be a zoom. */
const FINGER_MS = 90;
/** A finger still on its key after this long holds it down; until then it may slide to another. */
const HOLD_MS = 500;
/** Two such fingers zoom once they are so much closer together or further apart; until then they type. */
const ZOOM_PX = 24;
/** A press this near a key is meant for it, in the model's millimetres. */
const SLACK = { mouse: 0.8, finger: 2.5 };

/** What of the hall the keys need. */
export interface KeyedHall {
  rayAt: (at: [number, number]) => Ray;
  keys: {
    at: (ray: Ray, slack: number, stick?: string) => string | null;
    touches: (ray: Ray) => boolean;
    press: (wanted: ReadonlyMap<string, number>, raised: ReadonlySet<string>) => void;
  };
}
type Point = Pick<PointerEvent, 'pointerId' | 'pointerType' | 'clientX' | 'clientY' | 'button'>;

/** A pointer on a key. */
interface Held {
  id: string;
  /** The machine has the press. */
  sent: boolean;
  /** Down for so short a time that a second finger may mean a zoom. */
  fresh: boolean;
  /** Shown large above the finger. */
  raised: boolean;
  /** Where the pointer is on the page. */
  spot: [number, number];
  timer?: ReturnType<typeof setTimeout>;
}
const far = ({ spot: [ax, ay] }: Held, { spot: [bx, by] }: Held) => Math.hypot(ax - bx, ay - by);
/** The stick a direction belongs to, or undefined for a plain key. */
const stickOf = (id: string) => /^(joy)\./.exec(id)?.[1];
/** What one wants to go on for as long as it is held: these go down at once. */
const RUNS = new Set(['bksp', 'up', 'down', 'left', 'right', 'joy.u', 'joy.d', 'joy.l', 'joy.r']);

/**
 * The keys on a model as keys: a click or a tap presses one, as on the station's
 * device drawing, and one typed on the visitor's own keyboard goes down with it.
 * The model is only told which keys are down; the sender is the drawing's own.
 */
export class ModelKeys {
  /** False when the machine knows no pointer. */
  readonly pointer: boolean;
  private sender: ReturnType<typeof createDeviceSender>;
  private byCode = new Map<string, string>();
  private typing = new Set<string>();
  private held = new Map<number, Held>();
  /** Two fingers that came down together on keys, and how far apart. */
  private pair: { fingers: [Held, Held]; apart: number } | null = null;
  /** Which of its two Shift keys was tapped. */
  private tapped = new Map<ModRole, string>();

  constructor(private drawing: DeviceDrawing, private hall: KeyedHall, control: () => StreamControlHandle | null) {
    this.pointer = drawing.pointer !== 'none';
    this.sender = createDeviceSender(drawing, control);
    this.sender.subscribe(() => this.show());
    for (const { id, codes = [] } of drawing.keys) for (const code of codes) this.byCode.set(code, id);
  }

  private show() {
    const { pressed, latched } = this.sender.snapshot();
    const wanted = new Map<string, number>();
    for (const [role, id] of this.tapped) if (latched.has(role)) wanted.set(id, LATCHED);
    const held = [...this.held.values()];
    for (const id of [...pressed, ...this.typing, ...held.map((one) => one.id)]) wanted.set(id, 1);
    this.hall.keys.press(wanted, new Set(held.filter(({ raised }) => raised).map(({ id }) => id)));
  }

  at({ clientX, clientY, pointerType }: Point, stick?: string) {
    const slack = stick ? Infinity : SLACK[pointerType === 'touch' ? 'finger' : 'mouse'];
    return this.hall.keys.at(this.hall.rayAt([clientX, clientY]), slack, stick);
  }

  /** Whether a pointer is on the machine at all. */
  onCase({ clientX, clientY }: Point) { return this.hall.keys.touches(this.hall.rayAt([clientX, clientY])); }

  /** Whether a key is shown large above the finger on it: a letter, and no button that is larger than the finger. */
  private lifts(id: string) { return !(id in this.drawing.mods) && !stickOf(id) && id !== 'space' && !this.drawing.buttons; }

  /** Whether one more finger is on a key too, as when two thumbs type. */
  chord(event: Point) { return this.held.size > 0 && this.at(event) !== null; }

  /** Whether two fingers that came down on keys turn out to zoom. */
  get zooming() {
    if (!this.pair || this.pair.fingers.some(({ sent }) => sent)) return false;
    const { fingers: [a, b], apart } = this.pair;
    return Math.abs(far(a, b) - apart) > ZOOM_PX;
  }

  /** Takes a pointer that comes down on a key. */
  down(event: Point): boolean {
    if (event.pointerType === 'mouse' && event.button !== 0) return false;
    const id = this.at(event);
    if (!id) return false;
    const role = this.drawing.mods[id];
    if (role) this.tapped.set(role, id);
    const finger = event.pointerType === 'touch';
    const held: Held = {
      id, sent: false, fresh: finger, raised: finger && this.lifts(id), spot: [event.clientX, event.clientY],
    };
    const [other, more] = this.held.values();
    this.pair = finger && other?.fresh && !more ? { fingers: [other, held], apart: far(other, held) } : null;
    this.held.set(event.pointerId, held);
    if (!finger) this.send(held);
    else {
      hapticTap();
      this.show();
      held.timer = setTimeout(() => {
        held.fresh = false;
        // One of two that may yet zoom waits, or that would delete a letter.
        if ((role || RUNS.has(held.id)) && !this.pair?.fingers.includes(held)) this.send(held);
        else held.timer = setTimeout(() => this.send(held), HOLD_MS - FINGER_MS);
      }, FINGER_MS);
    }
    return true;
  }

  /** A finger that slides goes on to the key it is on then, until it is lifted or has
   *  held one; on a stick it pushes that another way. False when it holds no key. */
  move(event: Point): boolean {
    const held = this.held.get(event.pointerId);
    if (!held) return false;
    held.spot = [event.clientX, event.clientY];
    const stick = stickOf(held.id);
    if (!stick && (held.sent || held.id in this.drawing.mods)) return true;
    const id = this.at(event, stick);
    // Back over the middle of a stick is no press on it.
    if (!id || id === held.id || id === `${stick}.c`) return true;
    if (!stick && (id in this.drawing.mods || stickOf(id))) return true;
    const before = held.id;
    held.id = id;
    hapticTap();
    if (stick) {
      if (held.sent) this.release(before);
      held.sent = false;
      if (!held.fresh) this.send(held);
    } else held.raised = this.lifts(id);
    this.show();
    return true;
  }

  private send(held: Held) {
    if (held.sent) return;
    // Two thumbs overlap: what came down first goes first.
    for (const other of this.held.values()) {
      if (other === held) break;
      this.send(other);
    }
    clearTimeout(held.timer);
    // The same letter twice, by both thumbs.
    if ([...this.held.values()].some(({ id, sent }) => sent && id === held.id)) this.sender.release(held.id);
    Object.assign(held, { sent: true, fresh: false });
    this.sender.press(held.id);
  }

  private sendAll() { for (const held of this.held.values()) this.send(held); }

  /** Unless another pointer is on the key too. */
  private release(id: string) {
    if (![...this.held.values()].some((held) => held.id === id && held.sent)) this.sender.release(id);
  }

  /** Lets go of the key a pointer holds; false when it holds none. */
  up({ pointerId, type }: Pick<Point, 'pointerId'> & { type?: string }): boolean {
    const held = this.held.get(pointerId);
    if (!held) return false;
    // The phone took the finger for a gesture of its own: that was no press.
    if (type !== 'pointercancel') {
      // A key under another finger still belongs to the Shift that comes up here.
      if (held.id in this.drawing.mods) this.sendAll();
      this.send(held);
    }
    clearTimeout(held.timer);
    this.held.delete(pointerId);
    this.pair = null;
    if (held.sent) this.release(held.id);
    this.show();
    return true;
  }

  /** A key of the visitor's own keyboard: it is sent as it is, and only shown here. */
  typed(code: string, down: boolean) {
    // A Mac never reports a key that is let go of while Command is down.
    if (!down && code.startsWith('Meta') && isMacPlatform()) {
      this.typing.clear();
      this.show();
    }
    const id = this.byCode.get(code);
    if (!id || this.typing.has(id) === down) return;
    if (down) this.typing.add(id);
    else this.typing.delete(id);
    this.show();
  }

  /** The fingers do something else now. What was typed before is still on its way. */
  drop() {
    const held = [...this.held.values()];
    this.held.clear();
    this.pair = null;
    for (const { id, sent, timer } of held) {
      clearTimeout(timer);
      if (sent) this.sender.release(id);
    }
    this.show();
  }

  /** Nothing stays pressed. */
  letGo() {
    this.drop();
    this.typing.clear();
    this.sender.releaseAll();
  }
}

/** The keys on a station's model: those of a device by its drawing, and those of an ordinary computer by the page's
 *  drawing of its keyboard. Null for a machine with neither, and for one with doors and trays, which is used in ways
 *  of its own. */
export function modelKeys(station: string, hall: KeyedHall, control: () => StreamControlHandle | null): SeatKeys | null {
  const drawing = deviceDrawingFor(station);
  if (drawing) return drawing.parts ? null : new ModelKeys(drawing, hall, control);
  const board = boardFor(station);
  return board ? new BoardKeys(board, hall, control) : null;
}
