import type { Hall } from './hall/engine';
import type { Thing } from './hall/tour';
import { toggleFullScreen } from './fullScreenMode';
import { listenToGamepad } from './gamepad';

const CLICK_PX = 6;
/** Escape first lets go of the mouse; one soon after it is still the same press. */
const ESCAPE_REST_MS = 400;

const MOVES: Record<string, [ahead: number, right: number]> = {
  KeyW: [1, 0], ArrowUp: [1, 0],
  KeyS: [-1, 0], ArrowDown: [-1, 0],
  KeyA: [0, -1], ArrowLeft: [0, -1],
  KeyD: [0, 1], ArrowRight: [0, 1],
};

/** Two fingers, one of which has just moved: how much further apart they are, and
 *  the point between them before and after. */
export function pinch(fingers: Map<number, [number, number]>, { pointerId, clientX, clientY }: Pick<PointerEvent, 'pointerId' | 'clientX' | 'clientY'>) {
  const look = () => {
    const [a, b] = [...fingers.values()];
    return { far: Math.max(1, Math.hypot(a[0] - b[0], a[1] - b[1])), middle: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] as [number, number] };
  };
  const before = look();
  fingers.set(pointerId, [clientX, clientY]);
  const after = look();
  return { by: after.far / before.far, from: before.middle, to: after.middle };
}

/** How much closer a turn of the wheel brings things; browsers send a trackpad's pinch as one with Ctrl. */
export const wheelZoom = ({ deltaMode, deltaY, ctrlKey }: WheelEvent) => (
  Math.exp((deltaMode === 1 ? deltaY * 24 : deltaY) * (ctrlKey ? -0.01 : -0.0015)));

/** A tap anywhere is for what one aims at. Only a button, a drive or a paper may be tapped by itself,
 *  and of the machine one aims at its screen or what comes apart. */
export function byItself(tapped: Thing, aimed: Thing | null) {
  if (tapped.kind === 'machine' || (tapped.kind === 'apart' && tapped.body)) {
    return !tapped.beside && aimed !== null && aimed.kind !== 'board' && aimed.station === tapped.station
      && (aimed.kind === 'machine' || aimed.kind === 'apart');
  }
  return ['apart', 'manual', 'paper', 'part'].includes(tapped.kind);
}

/** What the page is showing, and what it can be asked to do. */
export interface Asked {
  /** A page to read lies over the hall. */
  reading: boolean;
  /** A machine is being taken apart. */
  apart: boolean;
  /** A machine is being used, or a paper guide read: mouse and keys are its own (seatInput.ts, papersInput.ts). */
  seated: boolean;
  home: () => void;
  open: (thing: Thing) => void;
  read: (station: string) => void;
  /** Takes a machine apart, or puts it together again. */
  takeApart: (thing: Thing | null) => void;
  list: () => void;
  /** Holds up one of the printouts one carries, by its number. */
  carried: (number: number) => void;
  /** Escape with a free mouse, or a tap beside the parts. A page to read takes its own Escape while it is there. */
  escape: () => void;
  onCapture: (held: boolean) => void;
}

export interface Controls {
  /** Captures the mouse, as a game does. Has to follow a click or a key. */
  capture: () => void;
  /** Lets go of the mouse; says whether it was held. */
  release: () => boolean;
  stop: () => void;
}

/**
 * Mouse, touch and keys of the hall. `ask` gives the page as it is at each event,
 * so one set of listeners lasts as long as the hall and no key is lost between.
 */
export function listenToHall(canvas: HTMLCanvasElement, hall: Hall, ask: () => Asked): Controls {
  const ending = new AbortController();
  const { signal } = ending;
  const touch = window.matchMedia('(pointer: coarse)').matches;
  const held = () => document.pointerLockElement === canvas;
  let letGoAt = -Infinity;

  // Without the mouse one drags to look round.
  const refused = () => { if (!signal.aborted) ask().onCapture(false); };
  const capture = () => {
    if (touch || held()) return;
    if (!canvas.requestPointerLock) { refused(); return; }
    // Older browsers return nothing and report a refusal by an event.
    void Promise.resolve(canvas.requestPointerLock()).catch(refused);
  };
  const release = () => {
    const was = held();
    if (was) document.exitPointerLock();
    letGo();
    return was;
  };
  document.addEventListener('pointerlockerror', refused, { signal });
  document.addEventListener('pointerlockchange', () => {
    if (held()) hall.pointer = null;
    else {
      letGoAt = performance.now();
      letGo();
    }
    ask().onCapture(held());
  }, { signal });

  // --- the feet ---------------------------------------------------------------
  const down = new Set<string>();
  const push = (run: boolean) => {
    const at = { ahead: 0, right: 0, run };
    for (const code of down) {
      at.ahead += MOVES[code][0];
      at.right += MOVES[code][1];
    }
    at.ahead = Math.sign(at.ahead);
    at.right = Math.sign(at.right);
    hall.push(at);
  };
  function letGo() {
    down.clear();
    push(false);
  }

  // --- mouse and touch --------------------------------------------------------
  let grip: { id: number; x: number; y: number; moved: number } | null = null;
  const fingers = new Map<number, [number, number]>();
  canvas.addEventListener('pointerdown', (event) => {
    // The browser's menu, which another button opens, keeps the release to itself.
    if (held() || ask().seated || event.button !== 0) return;
    fingers.set(event.pointerId, [event.clientX, event.clientY]);
    canvas.setPointerCapture(event.pointerId);
    if (grip) { grip.moved = Infinity; return; }
    grip = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: 0 };
  }, { signal });
  canvas.addEventListener('pointermove', (event) => {
    if (held() || ask().seated) return;
    // Let go of where the page did not hear of it: nobody drags any more.
    if (grip && event.pointerType === 'mouse' && !(event.buttons & 1)) {
      fingers.delete(grip.id);
      grip = null;
    }
    if (!grip) {
      if (event.pointerType === 'mouse') hall.pointer = [event.clientX, event.clientY];
      return;
    }
    const page = ask();
    if (fingers.size === 2 && fingers.has(event.pointerId)) {
      const { by, from, to } = pinch(fingers, event);
      if (page.apart) hall.bench.zoom(1 / by);
      else hall.zoom(by, from, to);
      if (event.pointerId === grip.id) grip = { ...grip, x: event.clientX, y: event.clientY };
      return;
    }
    if (event.pointerId !== grip.id) return;
    const [dx, dy] = [event.clientX - grip.x, event.clientY - grip.y];
    grip = { ...grip, x: event.clientX, y: event.clientY, moved: grip.moved + Math.abs(dx) + Math.abs(dy) };
    if (grip.moved <= CLICK_PX) return;
    if (page.apart) hall.bench.orbit(dx, dy);
    else hall.aim(dx, dy, event.pointerType === 'mouse' ? 0.004 : 0.006);
  }, { signal });
  canvas.addEventListener('pointerleave', () => { if (!grip) hall.pointer = null; }, { signal });
  canvas.addEventListener('mousemove', (event) => {
    // Some browsers now and then report one wild jump of a captured mouse.
    if (held() && Math.abs(event.movementX) + Math.abs(event.movementY) < 600) hall.aim(event.movementX, event.movementY);
  }, { signal });
  const lift = (event: PointerEvent) => {
    fingers.delete(event.pointerId);
    if (!grip || event.pointerId !== grip.id) return;
    const clicked = event.type === 'pointerup' && grip.moved <= CLICK_PX;
    grip = null;
    if (!clicked) return;
    const page = ask();
    const spot: [number, number] = [event.clientX, event.clientY];
    if (page.apart) {
      if (!hall.pickPart(spot)) page.escape();
      return;
    }
    if (hall.away) return;
    const tapped = hall.thingAt(spot);
    if (event.pointerType === 'mouse') {
      if (tapped) page.open(tapped);
      else capture();
      return;
    }
    const aimed = hall.aimed();
    const thing = tapped && byItself(tapped, aimed) ? tapped : aimed ?? tapped;
    if (thing) { page.open(thing); return; }
    const floor = hall.floorAt(spot);
    if (floor) hall.walkTo(floor);
  };
  canvas.addEventListener('pointerup', lift, { signal });
  canvas.addEventListener('pointercancel', lift, { signal });
  canvas.addEventListener('mousedown', (event) => {
    if (!held() || event.button !== 0 || hall.away) return;
    const thing = hall.aimed();
    if (thing) ask().open(thing);
  }, { signal });

  canvas.addEventListener('contextmenu', (event) => { if (held()) event.preventDefault(); }, { signal });

  canvas.addEventListener('wheel', (event) => {
    event.preventDefault();
    if (ask().seated) return;
    const by = wheelZoom(event);
    if (ask().apart) hall.bench.zoom(1 / by);
    else hall.zoom(by, [event.clientX, event.clientY]);
  }, { passive: false, signal });

  // --- keys ---------------------------------------------------------------------
  window.addEventListener('keydown', (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey) { letGo(); return; }
    const { target, key, code } = event;
    if (target instanceof HTMLElement && target.closest('select, input') && event.key !== 'Escape') return;
    // In full screen the browser leaves a short Escape to the page.
    if (key === 'Escape' && held()) { release(); return; }
    const page = ask();
    if (page.seated) return;
    if (page.reading) {
      // Heard here only when there is no page: it is still to come, or did not load.
      if (key === 'Escape') page.escape();
      return;
    }
    if (page.apart) {
      // The O that took it apart may still be down.
      if (event.repeat || (key !== 'Escape' && code !== 'KeyO')) return;
      page.escape();
      event.preventDefault();
      return;
    }
    if (key === 'Shift') { if (down.size) push(true); return; }
    const onControl = target instanceof HTMLElement && target.closest('button, a') !== null;
    if (code in MOVES) {
      if (!event.repeat) capture();
      down.add(code);
      push(event.shiftKey);
    } else if (key === 'Home') page.home();
    else if (key === 'Escape') { if (!event.repeat && performance.now() - letGoAt > ESCAPE_REST_MS) page.escape(); }
    else if (event.repeat || hall.away) return;
    else if (key === 'Enter' && !onControl) {
      const thing = hall.aimed();
      if (thing) page.open(thing);
    } else if (code === 'KeyE') {
      const thing = hall.aimed();
      if (thing?.kind === 'board') page.open(thing);
      else if (thing) page.read(thing.station);
    } else if (code === 'KeyO') page.takeApart(hall.thingAt(hall.pointer));
    else if (code === 'KeyL') page.list();
    else if (code === 'KeyF') toggleFullScreen(canvas);
    else if (/^Digit[1-9]$/.test(code)) page.carried(Number(code.slice(5)));
    else return;
    event.preventDefault();
  }, { signal });
  window.addEventListener('keyup', ({ key, code, shiftKey }) => {
    if (down.delete(code) || (key === 'Shift' && down.size)) push(shiftKey);
  }, { signal });
  window.addEventListener('blur', letGo, { signal });
  const endGamepad = listenToGamepad(hall, ask);

  return {
    capture,
    release,
    stop: () => {
      release();
      endGamepad();
      ending.abort();
    },
  };
}
