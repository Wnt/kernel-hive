import type { StreamControlHandle } from '../three/useStreamControl';
import { MouseChord } from '../input/mouseChord';
import { resolveMoveSamples } from '../input/moveSamples';
import { currentFullscreenElement } from '../ui/fullscreen';
import { giveKeysBackAfterClicks, isDeviceKeyActivation, isDeviceKeyTabNav, isTypingField, needsPreventDefault } from '../ui/grid/StreamView/keyboardLock';
import { EdgePan } from './edgePan';
import type { GuideHand } from './guideAside';
import type { Hall } from './hall/engine';
import { STEP_BACK } from './gamepad';
import { pinch, wheelZoom } from './input';
import type { SeatKeys } from './boardKeys';
import type { TouchControl } from '../ui/grid/StreamView/useTouchControl';

/** Escape held this long gets up; let go of sooner it belongs to the machine. */
export const HOLD_MS = 700;
/** A machine that looks at its keyboard fifty times a second has to see the press. */
const TAP_MS = 80;
/** Away from the screen this long, the machine's own cursor may be elsewhere. */
const AWAY_MS = 1000;
/** A finger beside the screen that goes further than this moves the pointer, and no longer gets up. */
const DRAG_PX = 8;

/** What the mouse and the fingers of one seat share. */
export interface Hands {
  /** The station page's own fingers: they move the machine's pointer as on a trackpad. */
  touch: Pick<TouchControl, 'controller' | 'trackpadRef'>;
  /** The mouse buttons that are down in the machine. */
  pressed: Set<number>;
  /** Where in its picture the pointer was put last; null when a finger has moved it since. */
  spot: { current: { x: number; y: number } | null };
}

interface Asked {
  control: StreamControlHandle | null;
  /** A page to answer lies over the machine, and the keys are its own. */
  paused: boolean;
  /** Something was done to the machine. */
  onInput: () => void;
  /** Escape is held down, or not any more. */
  onHold: (holding: boolean) => void;
  onLeave: (byKey: boolean) => void;
  /** A finger tapped the machine's own keyboard. */
  onKeyboard: () => void;
  /** Opens and shuts a drive or a door of the machine. */
  hand: {
    at: (at: [number, number]) => string | null;
    click: (id: string) => void;
    /** Brings a part that is too small for a finger closer instead, and says so. */
    nearer: (id: string, at: [number, number]) => boolean;
  };
  /** The keys on the model, on a machine where they can be pressed. */
  keys: SeatKeys | null;
  /** The machine's paper guide, on its desk or held beside it. */
  guide: GuideHand;
}

/**
 * Mouse, touch and keys of the machine one sits at. Its screen takes the pointer. One
 * finger anywhere moves it as on a trackpad and two zoom, a click or a tap beside the
 * screen gets up, and every key is the machine's but for a long Escape.
 */
export function listenAtSeat(canvas: HTMLCanvasElement, hall: Hall, { touch, pressed, spot }: Hands, ask: () => Asked): () => void {
  const ending = new AbortController();
  const { signal } = ending;

  // --- mouse and touch ----------------------------------------------------------
  const chord = new MouseChord((button, down, x, y) => ask().control?.sendMouseButton(button, down, x, y), pressed);
  /** The pointer that pressed on the screen, and one that pressed beside it. */
  let on: number | null = null;
  let beside: Pick<PointerEvent, 'pointerId' | 'clientX' | 'clientY'> | null = null;
  /** Where that one was let go of, beside the screen too. */
  let aside: PointerEvent | null = null;
  const fingers = new Map<number, [number, number]>();
  let pinching = false;
  /** The pen whose contact is a right click, because the page's button asked for one. */
  let right: number | null = null;
  let leftAt = -Infinity;
  const pointAt = (x: number, y: number, nearest: boolean) => {
    const spot = hall.seat.settled && ask().keys?.pointer !== false ? hall.screenAt([x, y], nearest) : null;
    const size = ask().control?.getResolution();
    if (!spot || !size) return null;
    return { x: Math.round(spot[0] * (size.w - 1)), y: Math.round(spot[1] * (size.h - 1)) };
  };
  /** Puts the machine's pointer under the mouse; false when that is off the screen. */
  const putMouse = (x: number, y: number, held: boolean) => {
    const point = pointAt(x, y, held);
    if (!point) return false;
    const last = spot.current;
    if (point.x !== last?.x || point.y !== last.y) ask().control?.sendMouseMove(point.x, point.y);
    spot.current = point;
    return true;
  };
  const pan = new EdgePan(hall, canvas, ([x, y]) => {
    if (ask().paused) pan.stop();
    else putMouse(x, y, on !== null);
  });
  const over = (is: boolean) => { canvas.dataset.over = is ? 'screen' : 'room'; };
  const handOf = ({ pointerId, button, buttons, type }: PointerEvent) => (pointerId !== right ? { pointerId, button, buttons, type }
    : { pointerId, button: button === 0 ? 2 : button, buttons: buttons & 1 ? 2 : 0, type });

  /** A finger on a trackpad has no place in the picture; one that points has. */
  const placeOf = (x: number, y: number) => {
    if (touch.trackpadRef.current) {
      spot.current = null;
      return { x: 0, y: 0 };
    }
    spot.current = pointAt(x, y, true) ?? spot.current;
    return spot.current ?? { x: 0, y: 0 };
  };
  const putFinger = (pointerId: number, clientX: number, clientY: number, time: number) => {
    on = pointerId;
    ask().onInput();
    const { x, y } = placeOf(clientX, clientY);
    touch.controller.begin(pointerId, x, y, time, clientX, clientY);
  };
  const moveFinger = (event: PointerEvent) => {
    if (event.pointerId === beside?.pointerId && touch.trackpadRef.current && ask().keys?.pointer !== false
      && Math.hypot(event.clientX - beside.clientX, event.clientY - beside.clientY) > DRAG_PX) {
      const { pointerId, clientX, clientY } = beside;
      beside = null;
      putFinger(pointerId, clientX, clientY, event.timeStamp);
    }
    if (event.pointerId !== on) return;
    for (const { clientX, clientY } of resolveMoveSamples(event)) {
      const { x, y } = placeOf(clientX, clientY);
      touch.controller.move(event.pointerId, x, y, event.timeStamp, clientX, clientY);
    }
  };

  canvas.addEventListener('pointerdown', (event) => {
    event.preventDefault();
    // A long press has no click, and would leave its own to the next one.
    aside = null;
    if (!hall.seat.settled || ask().paused) return;
    ask().control?.setAudioEnabled(true);
    const { pointerId, pointerType, clientX, clientY } = event;
    if (pointerType === 'touch') {
      fingers.set(pointerId, [clientX, clientY]);
      canvas.setPointerCapture(pointerId);
      // A finger that holds a key leaves the others free to press more of them.
      if (fingers.size > 1 && !ask().keys?.chord(event)) {
        ask().keys?.drop();
        ask().guide.drop();
        // What the first finger held is let go of.
        touch.controller.cancel();
        if (on !== null) chord.lost(on, spot.current?.x, spot.current?.y);
        [on, beside, pinching] = [null, null, true];
        return;
      }
    }
    const { guide } = ask();
    if (guide.over(event)) {
      guide.down(event);
      canvas.setPointerCapture(pointerId);
      return;
    }
    if (ask().keys?.down(event)) {
      canvas.setPointerCapture(pointerId);
      ask().onInput();
      return;
    }
    if (!hall.screenAt([clientX, clientY])) {
      // Between two keys, or on the case round them: a miss, not a way out.
      if (ask().keys?.onCase(event)) return;
      if (on === null && guide.lies(event)) { guide.down(event); return; }
      if (on === null && event.button === 0) beside = { pointerId, clientX, clientY };
      return;
    }
    const point = pointAt(clientX, clientY, false);
    if (!point || (on !== null && on !== pointerId)) return;
    if (pointerType === 'touch') { putFinger(pointerId, clientX, clientY, event.timeStamp); return; }
    if (pointerType === 'pen' && touch.controller.takeArm()) right = pointerId;
    on = pointerId;
    spot.current = point;
    canvas.setPointerCapture(pointerId);
    ask().onInput();
    chord.down(handOf(event), point.x, point.y);
  }, { signal });
  canvas.addEventListener('pointermove', (event) => {
    if (ask().paused) return;
    if (pinching) {
      if (fingers.size !== 2 || !fingers.has(event.pointerId)) return;
      const { by, from, to } = pinch(fingers, event);
      hall.zoom(by, from, to);
      return;
    }
    if (event.pointerType === 'touch') {
      if (fingers.has(event.pointerId)) fingers.set(event.pointerId, [event.clientX, event.clientY]);
      const { keys } = ask();
      if (keys?.move(event)) {
        if (!keys.zooming || fingers.size !== 2) return;
        keys.drop();
        pinching = true;
        return;
      }
      moveFinger(event);
      return;
    }
    if (on === null && (ask().guide.has(event.pointerId) || ask().guide.over(event))) {
      canvas.dataset.over = 'part';
      if (leftAt === Infinity) leftAt = event.timeStamp;
      return;
    }
    if (on !== null && event.pointerId !== on) return;
    const held = event.pointerId === on;
    let there = false;
    for (const { clientX, clientY } of resolveMoveSamples(event)) {
      there = pointAt(clientX, clientY, held) !== null;
      if (!there) continue;
      if (spot.current === null || event.timeStamp - leftAt > AWAY_MS) ask().control?.sendRehomeHint?.();
      leftAt = Infinity;
      putMouse(clientX, clientY, held);
    }
    if (event.pointerType === 'mouse') pan.follow([event.clientX, event.clientY]);
    if (!there && leftAt === Infinity) leftAt = event.timeStamp;
    const { keys } = ask();
    if (keys?.at(event)) canvas.dataset.over = 'key';
    else if (keys?.pointer === false) canvas.dataset.over = keys.onCase(event) ? 'machine' : 'room';
    else if (there || hall.screenAt([event.clientX, event.clientY])) over(true);
    else if (ask().hand.at([event.clientX, event.clientY]) || ask().guide.lies(event)) canvas.dataset.over = 'part';
    else over(false);
    if (held) chord.move(handOf(event), spot.current?.x, spot.current?.y);
  }, { signal });
  const lift = (event: PointerEvent) => {
    const { pointerId, clientX, clientY } = event;
    fingers.delete(pointerId);
    if (ask().keys?.up(event) || ask().guide.up(event)) return;
    if (pinching) {
      pinching = fingers.size > 0;
      return;
    }
    if (pointerId === on) {
      on = null;
      if (event.pointerType !== 'touch') {
        const point = pointAt(clientX, clientY, true) ?? spot.current;
        chord.up(handOf(event), point?.x, point?.y);
        right = null;
      } else if (event.type === 'pointercancel') touch.controller.cancel();
      else {
        const { x, y } = placeOf(clientX, clientY);
        touch.controller.end(pointerId, x, y, event.timeStamp, clientX, clientY);
      }
      return;
    }
    if (pointerId !== beside?.pointerId) return;
    beside = null;
    aside = event.type === 'pointerup' && !hall.screenAt([clientX, clientY]) ? event : null;
  };
  // Not before the click is over, or it would press what getting up brings under the finger.
  canvas.addEventListener('click', () => {
    const { hand } = ask();
    const spot: [number, number] = aside ? [aside.clientX, aside.clientY] : [0, 0];
    const drive = aside && hand.at(spot);
    if (drive) {
      if (aside?.pointerType !== 'touch' || !hand.nearer(drive, spot)) hand.click(drive);
    } else if (aside && hall.onPanel(spot)) { /* between two levers: a miss, not a way out */ }
    else if (aside?.pointerType === 'touch' && hall.onKeyboard([aside.clientX, aside.clientY])) ask().onKeyboard();
    else if (aside) leave(false);
    aside = null;
  }, { signal });
  canvas.addEventListener('pointerup', lift, { signal });
  // iOS lets sound start only as a finger is lifted, on the page's keyboard too.
  window.addEventListener('pointerup', () => ask().control?.setAudioEnabled(true), { capture: true, signal });
  canvas.addEventListener('pointercancel', lift, { signal });
  canvas.addEventListener('lostpointercapture', ({ pointerId }) => {
    ask().keys?.up({ pointerId });
    chord.lost(pointerId, spot.current?.x, spot.current?.y);
    if (on !== pointerId) return;
    touch.controller.cancel();
    [on, right] = [null, null];
  }, { signal });
  canvas.addEventListener('wheel', (event) => {
    event.preventDefault();
    if (ask().paused) return;
    if (event.ctrlKey) {
      pan.stop();
      hall.zoom(wheelZoom(event), [event.clientX, event.clientY]);
    } else if (pointAt(event.clientX, event.clientY, false)) ask().control?.sendWheel(event.deltaX, event.deltaY);
  }, { passive: false, signal });
  canvas.addEventListener('pointerleave', () => pan.stop(), { signal });
  canvas.addEventListener('contextmenu', (event) => event.preventDefault(), { signal });

  // --- keys -----------------------------------------------------------------------
  giveKeysBackAfterClicks(signal);
  let escape = 0;
  const letEscapeGo = () => {
    window.clearTimeout(escape);
    escape = 0;
    ask().onHold(false);
  };
  const tapEscape = (event: KeyboardEvent) => {
    const { control } = ask();
    control?.sendKeyEvent(event, true);
    window.setTimeout(() => control?.sendKeyEvent(event, false), TAP_MS);
  };
  const forward = (event: KeyboardEvent, down: boolean) => {
    event.stopImmediatePropagation(); // no key of the page's own while one sits here
    ask().control?.sendKeyEvent(event, down);
    ask().keys?.typed(event.code, down);
    if (needsPreventDefault(event, currentFullscreenElement() !== null) && !isDeviceKeyTabNav(event.target, event.key)) {
      event.preventDefault();
    }
  };
  window.addEventListener('keydown', (event) => {
    if (ask().paused) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      event.stopImmediatePropagation();
      if (event.repeat || escape) return;
      ask().keys?.typed(event.code, true);
      ask().onHold(true);
      escape = window.setTimeout(() => {
        leave(true);
      }, HOLD_MS);
      return;
    }
    if (isTypingField(event.target) || isDeviceKeyActivation(event.target, event.key)) return;
    ask().onInput();
    ask().control?.setAudioEnabled(true);
    forward(event, true);
  }, { capture: true, signal });
  window.addEventListener('keyup', (event) => {
    if (ask().paused) {
      // The page has this key now, but the machine may still hold it from before.
      if (event.key !== 'Escape') ask().control?.sendKeyEvent(event, false);
      else if (escape) letEscapeGo();
      ask().keys?.typed(event.code, false);
      return;
    }
    if (event.key === 'Escape') {
      event.stopImmediatePropagation();
      ask().keys?.typed(event.code, false);
      if (!escape) return;
      letEscapeGo();
      ask().onInput();
      tapEscape(event);
      return;
    }
    // Always passed on: a release the machine never hears leaves its key down.
    forward(event, false);
  }, { capture: true, signal });

  /** The window loses the keyboard, or one gets up: nothing stays pressed. */
  const letGo = () => {
    pan.stop();
    if (escape) letEscapeGo();
    touch.controller.cancel();
    const { control, guide, keys } = ask();
    guide.drop();
    keys?.letGo();
    control?.releaseAllKeys();
    for (const button of pressed) control?.sendMouseButton(button, false, spot.current?.x, spot.current?.y);
    pressed.clear();
    [on, right] = [null, null];
  };
  // Before the page hears of it: it closes the line to the machine first and stops this last.
  const leave = (byKey: boolean) => {
    letGo();
    ask().onLeave(byKey);
  };
  window.addEventListener(STEP_BACK, (event) => {
    if (ask().paused) return;
    event.preventDefault();
    leave(false);
  }, { signal });
  window.addEventListener('blur', letGo, { signal });
  window.addEventListener('pagehide', letGo, { signal });
  document.addEventListener('visibilitychange', () => { if (document.hidden) letGo(); }, { signal });

  return () => {
    letGo();
    ending.abort();
    delete canvas.dataset.over;
  };
}
