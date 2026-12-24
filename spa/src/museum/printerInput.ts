import type { StreamControlHandle } from '../three/useStreamControl';
import type { Hall } from './hall/engine';
import type { Aimed } from './hall/printers';
import { pinch, wheelZoom } from './input';

const CLICK_PX = 7;
/** A finger presses the panel this late, in case another one follows it to zoom. */
const FINGER_MS = 90;
/** The panel has to see a press before it is let go of. */
const TAP_MS = 80;
/** Millimetres one draws a sheet out of the bin before it is taken. */
const PULL = 50;
/** And so many pixels under a finger, which is less steady, however far off the printer stands. */
const FINGER_PULL_PX = 56;
const HOVER_MS = 40;

type Point = [number, number];
/** What is under a point of the page: the live panel, a place on the printer, a held sheet or nothing. */
export type Under = { on: 'glass' } | { on: 'printer'; aimed: Aimed } | { on: 'sheet'; index: number } | { on: 'room' };

export interface Asked {
  control: StreamControlHandle | null;
  /** The eye is so close to the panel that a touch goes to it. */
  touches: boolean;
  /** Sheets are held before the eyes. */
  sheets: boolean;
  onClick: (under: Under) => void;
  onHover: (under: Under) => void;
  /** A sheet was drawn out of the bin. */
  onPull: (key: string) => void;
  /** A sheet further on, or back. */
  onStep: (by: number) => void;
  onTurn: () => void;
  /** One step back: from the sheets or the panel to the printer, from the printer to the hall. */
  onBack: (byKey: boolean) => void;
  onInput: () => void;
}

/** Mouse, touch and keys of the printer one stands at. */
export function listenAtPrinter(canvas: HTMLCanvasElement, hall: Hall, ask: () => Asked): () => void {
  const ending = new AbortController();
  const { signal } = ending;
  const rig = () => hall.printers.rig;

  const underAt = (at: Point): Under => {
    const { sheets, touches } = ask();
    if (sheets) {
      const index = hall.sheetAt(at);
      return index === null ? { on: 'room' } : { on: 'sheet', index };
    }
    if (touches && hall.screenAt(at)) return { on: 'glass' };
    const aimed = hall.printerAt(at);
    return aimed ? { on: 'printer', aimed } : { on: 'room' };
  };

  // --- the panel's own touch ---------------------------------------------------
  let touching: { id: number; down: boolean; at: { x: number; y: number }; timer: number } | null = null;
  const panelAt = (at: Point) => {
    const spot = hall.screenAt(at, true);
    const size = ask().control?.getResolution();
    return spot && size ? { x: Math.round(spot[0] * (size.w - 1)), y: Math.round(spot[1] * (size.h - 1)) } : null;
  };
  const touchDown = () => {
    if (!touching || touching.down) return;
    window.clearTimeout(touching.timer);
    touching.down = true;
    const { x, y } = touching.at;
    ask().control?.sendMouseMove(x, y);
    ask().control?.sendMouseButton(0, true, x, y);
  };
  const touchUp = (soon = false) => {
    if (!touching) return;
    const { down, timer, at: { x, y } } = touching;
    window.clearTimeout(timer);
    touching = null;
    if (!down) return;
    const { control } = ask();
    const lift = () => control?.sendMouseButton(0, false, x, y);
    if (soon) window.setTimeout(lift, TAP_MS);
    else lift();
  };

  // --- mouse and fingers ---------------------------------------------------------
  const fingers = new Map<number, Point>();
  let pinching = false;
  /** `holds`: what it moves once it has gone further than a click. */
  let grip: { id: number; from: Point; at: Point; far: number; holds?: 'papers' | 'sheet' | 'view' } | null = null;
  const paperless = () => {
    rig()?.held.letGo();
    rig()?.loose.letGo();
  };
  /** Takes hold of what is under the place where the finger or the mouse was put down. */
  const take = (from: Point) => {
    const { sheets, touches } = ask();
    const papers = rig();
    if (!papers || hall.enlarged || touches) return 'view';
    hall.printers.aim(null);
    if (!sheets) return papers.loose.grab(hall.rayAt(from)) ? 'sheet' : 'view';
    papers.held.grab(hall.rayAt(from));
    return 'papers';
  };
  /** What a click was on, until the click itself has gone by. */
  let clicked: Under | null = null;

  canvas.addEventListener('pointerdown', (event) => {
    event.preventDefault();
    clicked = null;
    if (!hall.seat.settled || event.button !== 0) return;
    ask().control?.setAudioEnabled(true);
    const at: Point = [event.clientX, event.clientY];
    canvas.setPointerCapture(event.pointerId);
    if (event.pointerType === 'touch') {
      fingers.set(event.pointerId, at);
      if (fingers.size > 1) {
        // The first finger was no press after all, or is let go of.
        touchUp();
        paperless();
        [grip, pinching] = [null, true];
        return;
      }
    }
    if (touching || grip) return;
    const spot = underAt(at).on === 'glass' ? panelAt(at) : null;
    if (!spot) {
      grip = { id: event.pointerId, from: at, at, far: 0 };
      return;
    }
    ask().onInput();
    touching = { id: event.pointerId, down: false, at: spot, timer: 0 };
    if (event.pointerType === 'touch') touching.timer = window.setTimeout(touchDown, FINGER_MS);
    else touchDown();
  }, { signal });

  let hoveredAt = 0;
  canvas.addEventListener('pointermove', (event) => {
    const to: Point = [event.clientX, event.clientY];
    if (pinching) {
      if (fingers.size !== 2 || !fingers.has(event.pointerId)) return;
      const { by, from, to: middle } = pinch(fingers, event);
      hall.zoom(by, from, middle);
      return;
    }
    if (fingers.has(event.pointerId)) fingers.set(event.pointerId, to);
    if (touching?.id === event.pointerId) {
      const spot = panelAt(to);
      if (!spot) return;
      touching.at = spot;
      if (touching.down) ask().control?.sendMouseMove(spot.x, spot.y);
      return;
    }
    if (grip?.id === event.pointerId) {
      const [dx, dy] = [to[0] - grip.at[0], to[1] - grip.at[1]];
      const from = grip.at;
      grip.at = to;
      grip.far = Math.max(grip.far, Math.hypot(to[0] - grip.from[0], to[1] - grip.from[1]));
      if (grip.far <= CLICK_PX) return;
      const { sheets, touches } = ask();
      grip.holds ??= take(grip.from);
      if (grip.holds === 'papers') rig()?.held.drag(hall.rayAt(to));
      else if (grip.holds === 'sheet') rig()?.loose.drag(hall.rayAt(to));
      else if (hall.enlarged) hall.zoom(1, from, to);
      else if (!sheets && !touches) rig()?.turn(dx, dy);
      return;
    }
    if (event.pointerType === 'touch' || event.timeStamp - hoveredAt < HOVER_MS || !hall.seat.settled) return;
    hoveredAt = event.timeStamp;
    ask().onHover(underAt(to));
  }, { signal });

  const lift = (event: PointerEvent) => {
    fingers.delete(event.pointerId);
    if (pinching) {
      pinching = fingers.size > 0;
      return;
    }
    if (touching?.id === event.pointerId) {
      const short = !touching.down;
      if (short) touchDown();
      touchUp(short);
      return;
    }
    if (grip?.id !== event.pointerId) return;
    const { far, from, at, holds } = grip;
    grip = null;
    if (event.type !== 'pointerup') { paperless(); return; }
    if (far <= CLICK_PX) clicked = underAt(at);
    else if (holds === 'papers') {
      const by = rig()?.held.letGo();
      if (by) ask().onStep(by);
    } else if (holds === 'sheet') {
      const sheet = rig()?.loose.letGo();
      const gone = event.pointerType !== 'touch' || Math.hypot(at[0] - from[0], at[1] - from[1]) >= FINGER_PULL_PX;
      if (sheet?.pile === 'bin' && sheet.far > PULL && gone) ask().onPull(sheet.key);
    }
  };
  canvas.addEventListener('pointerup', lift, { signal });
  canvas.addEventListener('pointercancel', lift, { signal });
  // Not before the click is over, or it would press what stepping back brings under the finger.
  canvas.addEventListener('click', () => {
    const under = clicked;
    clicked = null;
    if (!under) return;
    if (under.on === 'room') ask().onBack(false);
    else ask().onClick(under);
  }, { signal });
  canvas.addEventListener('wheel', (event) => {
    event.preventDefault();
    hall.zoom(wheelZoom(event), [event.clientX, event.clientY]);
  }, { passive: false, signal });
  canvas.addEventListener('contextmenu', (event) => event.preventDefault(), { signal });

  // --- keys ------------------------------------------------------------------------
  window.addEventListener('keydown', (event) => {
    const { sheets } = ask();
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === 'Escape') { if (!event.repeat) ask().onBack(true); }
    else if (!sheets) return;
    else if (event.key === 'ArrowRight' || event.key === 'ArrowDown') ask().onStep(1);
    else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') ask().onStep(-1);
    else if (event.key === ' ' && event.target === document.body) ask().onTurn();
    else return;
    event.preventDefault();
    event.stopImmediatePropagation();
  }, { capture: true, signal });

  const letGo = () => {
    touchUp();
    paperless();
    [grip, pinching] = [null, false];
    fingers.clear();
  };
  window.addEventListener('blur', letGo, { signal });
  document.addEventListener('visibilitychange', () => { if (document.hidden) letGo(); }, { signal });

  return () => {
    letGo();
    ending.abort();
    delete canvas.dataset.over;
  };
}
