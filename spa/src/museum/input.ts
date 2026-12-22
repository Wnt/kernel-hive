import type { Hall, Stop } from './hall/engine';

const WHEEL_STEP = 60;
const WHEEL_REST_MS = 450;
const CLICK_PX = 6;

/** Mouse, touch and keys of the hall. Returns the function that stops listening. */
export function listenToHall(canvas: HTMLCanvasElement, hall: Hall, does: {
  step: (by: 1 | -1) => void;
  home: () => void;
  enter: () => void;
  choose: (stop: Stop) => void;
  stroll: () => void;
}): () => void {
  const ending = new AbortController();
  const { signal } = ending;
  const { keys } = hall.visitor;

  let grip: { id: number; x: number; y: number; moved: number } | null = null;
  canvas.addEventListener('pointerdown', (event) => {
    if (grip) return;
    grip = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: 0 };
    canvas.setPointerCapture(event.pointerId);
  }, { signal });
  canvas.addEventListener('pointermove', (event) => {
    if (!grip) {
      canvas.style.cursor = hall.pick(event.clientX, event.clientY, true).stop ? 'pointer' : 'grab';
      return;
    }
    if (event.pointerId !== grip.id) return;
    const [dx, dy] = [event.clientX - grip.x, event.clientY - grip.y];
    grip = { ...grip, x: event.clientX, y: event.clientY, moved: grip.moved + Math.abs(dx) + Math.abs(dy) };
    if (grip.moved <= CLICK_PX) return;
    hall.turn(dx, dy);
    canvas.style.cursor = 'grabbing';
  }, { signal });
  const release = (event: PointerEvent) => {
    if (!grip || event.pointerId !== grip.id) return;
    const clicked = event.type === 'pointerup' && grip.moved <= CLICK_PX;
    grip = null;
    canvas.style.cursor = 'grab';
    if (!clicked) return;
    const { stop, floor } = hall.pick(event.clientX, event.clientY);
    if (stop) does.choose(stop);
    else if (floor && hall.visitor.walk(floor)) {
      does.stroll();
      hall.redraw();
    }
  };
  canvas.addEventListener('pointerup', release, { signal });
  canvas.addEventListener('pointercancel', release, { signal });

  let pulled = 0;
  let rest = 0;
  let last = 0;
  canvas.addEventListener('wheel', (event) => {
    event.preventDefault();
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
    does.step(pulled > 0 ? 1 : -1);
    pulled = 0;
    rest = now + WHEEL_REST_MS;
  }, { passive: false, signal });

  window.addEventListener('keydown', (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const { target, key } = event;
    if (target instanceof HTMLElement && target.closest('select, input')) return;
    const onControl = target instanceof HTMLElement && target.closest('button, a') !== null;
    if (key === 'ArrowRight' || key === 'ArrowDown') does.step(1);
    else if (key === 'ArrowLeft' || key === 'ArrowUp') does.step(-1);
    else if (key === 'Home') does.home();
    else if (key === 'Enter' && !onControl) does.enter();
    else if (key === 'Shift') { keys.add('shift'); return; }
    else if (['w', 'a', 's', 'd'].includes(key.toLowerCase())) {
      keys.add(key.toLowerCase());
      does.stroll();
      hall.redraw();
    } else return;
    event.preventDefault();
  }, { signal });
  window.addEventListener('keyup', (event) => keys.delete(event.key.toLowerCase()), { signal });
  window.addEventListener('blur', () => keys.clear(), { signal });

  return () => ending.abort();
}
