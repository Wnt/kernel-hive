import type { StreamControlHandle } from '../three/useStreamControl';
import { MouseChord } from '../input/mouseChord';
import { resolveMoveSamples } from '../input/moveSamples';
import { isDeviceKeyActivation, isDeviceKeyTabNav, isTypingField, needsPreventDefault } from '../ui/grid/StreamView/keyboardLock';
import type { Hall } from './hall/engine';

/** Escape held this long gets up; let go of sooner it belongs to the machine. */
export const HOLD_MS = 700;
/** A machine that looks at its keyboard fifty times a second has to see the press. */
const TAP_MS = 80;
/** Away from the screen this long, the machine's own cursor may be elsewhere. */
const AWAY_MS = 1000;

interface Asked {
  control: StreamControlHandle | null;
  /** Something was done to the machine. */
  onInput: () => void;
  /** Escape is held down, or not any more. */
  onHold: (holding: boolean) => void;
  onLeave: (byKey: boolean) => void;
}

/**
 * Mouse, touch and keys of the machine one sits at. Its screen takes the pointer,
 * a click beside the screen gets up, and every key is the machine's but for a
 * long Escape.
 */
export function listenAtSeat(canvas: HTMLCanvasElement, hall: Hall, ask: () => Asked): () => void {
  const ending = new AbortController();
  const { signal } = ending;

  // --- mouse and touch ----------------------------------------------------------
  const pressed = new Set<number>();
  const chord = new MouseChord((button, down, x, y) => ask().control?.sendMouseButton(button, down, x, y), pressed);
  let last: { x: number; y: number } | null = null;
  /** The pointer that pressed on the screen, and one that pressed beside it. */
  let on: number | null = null;
  let beside: number | null = null;
  /** That one was let go of beside the screen too. */
  let aside = false;
  let leftAt = -Infinity;
  const pointAt = (x: number, y: number, nearest: boolean) => {
    const spot = hall.seat.settled ? hall.screenAt([x, y], nearest) : null;
    const size = ask().control?.getResolution();
    if (!spot || !size) return null;
    return { x: Math.round(spot[0] * (size.w - 1)), y: Math.round(spot[1] * (size.h - 1)) };
  };
  const over = (is: boolean) => { canvas.dataset.over = is ? 'screen' : 'room'; };

  canvas.addEventListener('pointerdown', (event) => {
    event.preventDefault();
    if (!hall.seat.settled) return;
    ask().control?.setAudioEnabled(true);
    if (!hall.screenAt([event.clientX, event.clientY])) {
      if (on === null && event.button === 0) beside = event.pointerId;
      return;
    }
    const point = pointAt(event.clientX, event.clientY, false);
    if (!point || (on !== null && on !== event.pointerId)) return;
    on = event.pointerId;
    last = point;
    canvas.setPointerCapture(event.pointerId);
    ask().onInput();
    chord.down(event, point.x, point.y);
  }, { signal });
  canvas.addEventListener('pointermove', (event) => {
    if (on !== null && event.pointerId !== on) return;
    const held = event.pointerId === on;
    let point = null;
    for (const { clientX, clientY } of resolveMoveSamples(event)) {
      point = pointAt(clientX, clientY, held);
      if (!point) continue;
      if (last === null || event.timeStamp - leftAt > AWAY_MS) ask().control?.sendRehomeHint?.();
      leftAt = Infinity;
      if (point.x !== last?.x || point.y !== last.y) ask().control?.sendMouseMove(point.x, point.y);
      last = point;
    }
    if (!point && leftAt === Infinity) leftAt = event.timeStamp;
    over(point !== null || Boolean(hall.screenAt([event.clientX, event.clientY])));
    if (held) chord.move(event, last?.x, last?.y);
  }, { signal });
  const lift = (event: PointerEvent) => {
    if (event.pointerId === on) {
      const point = pointAt(event.clientX, event.clientY, true) ?? last;
      chord.up(event, point?.x, point?.y);
      on = null;
      return;
    }
    if (event.pointerId !== beside) return;
    beside = null;
    aside = event.type === 'pointerup' && !hall.screenAt([event.clientX, event.clientY]);
  };
  // Not before the click is over, or it would press what getting up brings under the finger.
  canvas.addEventListener('click', () => {
    if (aside) ask().onLeave(false);
    aside = false;
  }, { signal });
  canvas.addEventListener('pointerup', lift, { signal });
  canvas.addEventListener('pointercancel', lift, { signal });
  canvas.addEventListener('lostpointercapture', ({ pointerId }) => {
    chord.lost(pointerId, last?.x, last?.y);
    if (on === pointerId) on = null;
  }, { signal });
  canvas.addEventListener('wheel', (event) => {
    event.preventDefault();
    if (pointAt(event.clientX, event.clientY, false)) ask().control?.sendWheel(event.deltaX, event.deltaY);
  }, { passive: false, signal });
  canvas.addEventListener('contextmenu', (event) => event.preventDefault(), { signal });

  // --- keys -----------------------------------------------------------------------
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
    if (needsPreventDefault(event, document.fullscreenElement !== null) && !isDeviceKeyTabNav(event.target, event.key)) {
      event.preventDefault();
    }
  };
  window.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      event.preventDefault();
      event.stopImmediatePropagation();
      if (event.repeat || escape) return;
      ask().onHold(true);
      escape = window.setTimeout(() => {
        letEscapeGo();
        ask().onLeave(true);
      }, HOLD_MS);
      return;
    }
    if (isTypingField(event.target) || isDeviceKeyActivation(event.target, event.key)) return;
    ask().onInput();
    ask().control?.setAudioEnabled(true);
    forward(event, true);
  }, { capture: true, signal });
  window.addEventListener('keyup', (event) => {
    if (event.key === 'Escape') {
      event.stopImmediatePropagation();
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
    if (escape) letEscapeGo();
    const { control } = ask();
    control?.releaseAllKeys();
    for (const button of pressed) control?.sendMouseButton(button, false, last?.x, last?.y);
    pressed.clear();
    on = null;
  };
  window.addEventListener('blur', letGo, { signal });
  window.addEventListener('pagehide', letGo, { signal });
  document.addEventListener('visibilitychange', () => { if (document.hidden) letGo(); }, { signal });

  return () => {
    letGo();
    ending.abort();
    delete canvas.dataset.over;
  };
}
