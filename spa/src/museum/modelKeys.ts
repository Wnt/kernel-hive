import type { Ray } from 'three';
import { isMacPlatform } from '../three/composeKey';
import type { StreamControlHandle } from '../three/useStreamControl';
import { deviceDrawingFor } from '../ui/device/deviceRegistry';
import { createDeviceSender } from '../ui/device/deviceSender';
import type { DeviceDrawing, ModRole } from '../ui/device/deviceTypes';
import { hapticTap } from '../ui/keyboard/haptics';
import { LATCHED } from './hall/keybed';

/** A finger presses this late, in case another one follows it to zoom. */
const FINGER_MS = 90;
/** A finger still on its key after this long holds it down; until then it may slide to another. */
const HOLD_MS = 500;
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
  /** Down for so short a time that a second finger still means a zoom. */
  fresh: boolean;
  /** Shown large above the finger. */
  raised: boolean;
  timer?: ReturnType<typeof setTimeout>;
}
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

  /** Whether one more finger plays along with a key that is held down already. */
  chord(event: Point) {
    return this.held.size > 0 && ![...this.held.values()].some(({ fresh }) => fresh) && this.at(event) !== null;
  }

  /** Takes a pointer that comes down on a key. */
  down(event: Point): boolean {
    if (event.pointerType === 'mouse' && event.button !== 0) return false;
    const id = this.at(event);
    if (!id) return false;
    const role = this.drawing.mods[id];
    if (role) this.tapped.set(role, id);
    // Two thumbs overlap: what the first one is on comes before what the second one does.
    this.sendAll();
    const finger = event.pointerType === 'touch';
    const held: Held = { id, sent: false, fresh: finger, raised: finger && !role && !stickOf(id) && id !== 'space' };
    this.held.set(event.pointerId, held);
    if (!finger) this.send(held);
    else {
      hapticTap();
      this.show();
      held.timer = setTimeout(() => {
        held.fresh = false;
        if (role || RUNS.has(held.id)) this.send(held);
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
    } else held.raised = id !== 'space';
    this.show();
    return true;
  }

  private send(held: Held) {
    if (held.sent) return;
    clearTimeout(held.timer);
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

  /** Nothing stays pressed. */
  letGo() {
    for (const { timer } of this.held.values()) clearTimeout(timer);
    this.held.clear();
    this.typing.clear();
    this.sender.releaseAll();
  }
}

/** Null for a machine without a drawing whose keys the model could have, and for one
 *  with doors and trays, which is used in ways of its own. */
export function modelKeys(station: string, hall: KeyedHall, control: () => StreamControlHandle | null): ModelKeys | null {
  const drawing = deviceDrawingFor(station);
  return drawing && !drawing.parts ? new ModelKeys(drawing, hall, control) : null;
}
