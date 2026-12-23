import type { Hall, Thing } from './hall/engine';

const WHEEL_STEP = 60;
const WHEEL_REST_MS = 450;
const CLICK_PX = 6;
/** Escape first lets go of the mouse; one soon after it is still the same press. */
const ESCAPE_REST_MS = 400;

const MOVES: Record<string, [ahead: number, right: number]> = {
  KeyW: [1, 0], ArrowUp: [1, 0],
  KeyS: [-1, 0], ArrowDown: [-1, 0],
  KeyA: [0, -1], ArrowLeft: [0, -1],
  KeyD: [0, 1], ArrowRight: [0, 1],
};

/** What the page is showing, and what it can be asked to do. */
export interface Asked {
  /** Walking on one's own instead of following the tour. */
  free: boolean;
  /** A page to read lies over the hall. */
  reading: boolean;
  /** The machine the visitor stands at or looks at. */
  station: string | null;
  /** A machine is being taken apart. */
  apart: boolean;
  /** A machine is being used: mouse and keys are its own (seatInput.ts). */
  seated: boolean;
  step: (by: 1 | -1) => void;
  home: () => void;
  wander: () => void;
  open: (thing: Thing) => void;
  read: (station: string) => void;
  use: (station: string) => void;
  /** Takes the machine the visitor is at apart, if it can be. */
  takeApart: () => void;
  /** One step further apart, or back together. */
  part: (by: 1 | -1) => void;
  list: () => void;
  plan: () => void;
  /** Escape with a free mouse. */
  escape: () => void;
  onCapture: (state: 'held' | 'free' | 'refused') => void;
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
  let everHeld = false;

  const refused = () => { if (!signal.aborted) ask().onCapture(everHeld ? 'free' : 'refused'); };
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
    if (held()) {
      everHeld = true;
      hall.pointer = null;
    } else {
      letGoAt = performance.now();
      letGo();
    }
    ask().onCapture(held() ? 'held' : 'free');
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
    Object.assign(hall.visitor.push, at);
    hall.redraw();
  };
  function letGo() {
    down.clear();
    push(false);
  }

  // --- mouse and touch --------------------------------------------------------
  let grip: { id: number; x: number; y: number; moved: number } | null = null;
  const fingers = new Map<number, [number, number]>();
  const spread = () => {
    const [a, b] = [...fingers.values()];
    return Math.hypot(a[0] - b[0], a[1] - b[1]);
  };
  canvas.addEventListener('pointerdown', (event) => {
    if (held() || ask().seated) return;
    fingers.set(event.pointerId, [event.clientX, event.clientY]);
    canvas.setPointerCapture(event.pointerId);
    if (grip) { grip.moved = Infinity; return; }
    grip = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: 0 };
  }, { signal });
  canvas.addEventListener('pointermove', (event) => {
    if (held() || ask().seated) return;
    if (!grip) {
      if (event.pointerType === 'mouse') hall.pointer = [event.clientX, event.clientY];
      return;
    }
    const page = ask();
    if (page.apart && fingers.size === 2 && fingers.has(event.pointerId)) {
      const before = spread();
      fingers.set(event.pointerId, [event.clientX, event.clientY]);
      if (before > 0) hall.bench.zoom(before / Math.max(1, spread()));
      if (event.pointerId === grip.id) grip = { ...grip, x: event.clientX, y: event.clientY };
      return;
    }
    if (event.pointerId !== grip.id) return;
    const [dx, dy] = [event.clientX - grip.x, event.clientY - grip.y];
    grip = { ...grip, x: event.clientX, y: event.clientY, moved: grip.moved + Math.abs(dx) + Math.abs(dy) };
    if (grip.moved <= CLICK_PX) return;
    // On one's own the head turns the way of the hand; on the tour one drags the picture.
    if (page.apart) hall.bench.orbit(dx, dy);
    else if (page.free) hall.aim(dx, dy, event.pointerType === 'mouse' ? 0.004 : 0.006);
    else hall.turn(dx, dy);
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
    if (page.apart) { hall.pickPart(spot); return; }
    const thing = hall.thingAt(spot);
    if (thing) { page.open(thing); return; }
    if (touch || event.pointerType !== 'mouse') {
      const floor = hall.floorAt(spot);
      if (!floor) return;
      page.wander();
      hall.walkTo(floor);
      return;
    }
    page.wander();
    capture();
  };
  canvas.addEventListener('pointerup', lift, { signal });
  canvas.addEventListener('pointercancel', lift, { signal });
  canvas.addEventListener('mousedown', (event) => {
    if (!held() || event.button !== 0) return;
    const thing = hall.thingAt(null);
    if (thing) ask().open(thing);
  }, { signal });

  let pulled = 0;
  let rest = 0;
  let last = 0;
  canvas.addEventListener('wheel', (event) => {
    event.preventDefault();
    if (ask().seated) return;
    if (ask().apart) {
      hall.bench.zoom(Math.exp((event.deltaMode === 1 ? event.deltaY * 24 : event.deltaY) * 0.0015));
      return;
    }
    if (ask().free) return;
    const now = performance.now();
    // One notch, or one trackpad flick, is one stop: the flick's long tail keeps
    // extending the rest instead of carrying on down the row.
    if (now < rest) {
      if (now - last < 120) rest = Math.max(rest, now + 120);
      last = now;
      return;
    }
    if (now - last > 300) pulled = 0;
    last = now;
    pulled += event.deltaMode === 1 ? event.deltaY * 24 : event.deltaY;
    if (Math.abs(pulled) < WHEEL_STEP) return;
    ask().step(pulled > 0 ? 1 : -1);
    pulled = 0;
    rest = now + WHEEL_REST_MS;
  }, { passive: false, signal });

  // --- keys ---------------------------------------------------------------------
  window.addEventListener('keydown', (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey) { letGo(); return; }
    const { target, key, code } = event;
    if (target instanceof HTMLElement && target.closest('select, input') && event.key !== 'Escape') return;
    const page = ask();
    if (page.reading || page.seated) return;
    if (page.apart) {
      if (key === 'Escape') page.escape();
      else if (key === 'ArrowRight' || key === 'ArrowUp') page.part(1);
      else if (key === 'ArrowLeft' || key === 'ArrowDown') page.part(-1);
      else return;
      event.preventDefault();
      return;
    }
    if (key === 'Shift') { if (down.size) push(true); return; }
    const onControl = target instanceof HTMLElement && target.closest('button, a') !== null;
    if (code in MOVES && (page.free || code.startsWith('Key'))) {
      if (!page.free) page.wander();
      if (!event.repeat) capture();
      down.add(code);
      push(event.shiftKey);
    } else if (key === 'ArrowRight' || key === 'ArrowDown') page.step(1);
    else if (key === 'ArrowLeft' || key === 'ArrowUp') page.step(-1);
    else if (key === 'Home') page.home();
    else if (key === 'Escape') { if (!event.repeat && performance.now() - letGoAt > ESCAPE_REST_MS) page.escape(); }
    else if (event.repeat) return;
    else if (key === 'Enter' && !onControl) { if (page.station) page.use(page.station); }
    else if (code === 'KeyE') {
      const thing = page.free ? hall.thingAt(hall.pointer) : null;
      if (thing) page.open(thing);
      else if (page.station) page.read(page.station);
    } else if (code === 'KeyO') page.takeApart();
    else if (code === 'KeyL') page.list();
    else if (code === 'KeyM') page.plan();
    else return;
    event.preventDefault();
  }, { signal });
  window.addEventListener('keyup', ({ key, code, shiftKey }) => {
    if (down.delete(code) || (key === 'Shift' && down.size)) push(shiftKey);
  }, { signal });
  window.addEventListener('blur', letGo, { signal });

  return {
    capture,
    release,
    stop: () => {
      release();
      ending.abort();
    },
  };
}
