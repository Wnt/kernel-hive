import type { Ray } from 'three';
import { isMacPlatform } from '../three/composeKey';
import type { StreamControlHandle } from '../three/useStreamControl';
import { deviceDrawingFor } from '../ui/device/deviceRegistry';
import { createDeviceSender } from '../ui/device/deviceSender';
import type { DeviceDrawing, ModRole } from '../ui/device/deviceTypes';
import { LATCHED } from './hall/keybed';

/** A finger presses this late, in case another one follows it to zoom. */
const FINGER_MS = 90;
/** A press this near a key is meant for it, in the model's millimetres. */
const SLACK = { mouse: 0.8, finger: 2.5 };

/** What of the hall the keys need. */
export interface KeyedHall {
  rayAt: (at: [number, number]) => Ray;
  keys: {
    at: (ray: Ray, slack: number) => string | null;
    touches: (ray: Ray) => boolean;
    press: (wanted: ReadonlyMap<string, number>) => void;
  };
}
type Point = Pick<PointerEvent, 'pointerId' | 'pointerType' | 'clientX' | 'clientY' | 'button'>;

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
  private held = new Map<number, string>();
  /** Which of its two Shift keys was tapped. */
  private tapped = new Map<ModRole, string>();
  /** The press of a finger that has still to be made. */
  private late: { pointerId: number; press: () => void; timer: ReturnType<typeof setTimeout> } | null = null;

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
    for (const id of [...pressed, ...this.typing]) wanted.set(id, 1);
    this.hall.keys.press(wanted);
  }

  at({ clientX, clientY, pointerType }: Point) {
    return this.hall.keys.at(this.hall.rayAt([clientX, clientY]), pointerType === 'touch' ? SLACK.finger : SLACK.mouse);
  }

  /** Whether a pointer is on the machine at all. */
  onCase({ clientX, clientY }: Point) { return this.hall.keys.touches(this.hall.rayAt([clientX, clientY])); }

  /** Whether one more finger plays along with a key that is held down already. */
  chord(event: Point) { return this.held.size > 0 && !this.late && this.at(event) !== null; }

  /** Takes a pointer that comes down on a key. */
  down(event: Point): boolean {
    if (event.pointerType === 'mouse' && event.button !== 0) return false;
    const id = this.at(event);
    if (!id) return false;
    const { pointerId } = event;
    this.held.set(pointerId, id);
    if (id in this.drawing.mods) this.tapped.set(this.drawing.mods[id], id);
    if (event.pointerType !== 'touch' || this.held.size > 1) {
      this.sender.press(id);
      return true;
    }
    this.late = { pointerId, press: () => this.sender.press(id), timer: setTimeout(() => this.pressLate(), FINGER_MS) };
    return true;
  }

  private pressLate() {
    if (!this.late) return;
    clearTimeout(this.late.timer);
    const { press } = this.late;
    this.late = null;
    press();
  }

  /** Lets go of the key a pointer holds; false when it holds none. */
  up({ pointerId }: Pick<Point, 'pointerId'>): boolean {
    const id = this.held.get(pointerId);
    if (!id) return false;
    if (this.late?.pointerId === pointerId) this.pressLate();
    this.held.delete(pointerId);
    if (![...this.held.values()].includes(id)) this.sender.release(id);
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
    if (this.late) clearTimeout(this.late.timer);
    this.late = null;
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
