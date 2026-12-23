import { useEffect, useRef, useState } from 'react';
import type { BenchState } from './hall/bench';
import type { Hall } from './hall/engine';
import type { Unit } from './hall/place';

/** The panel under a machine that is being taken apart. */
export default function TakeApart({ hall, part, station, name, units, onClose }: {
  hall: Hall;
  part: number;
  station: string;
  name: string;
  units: Unit[];
  onClose: () => void;
}) {
  const [unit, setUnit] = useState(units[0]);
  const [state, setState] = useState<BenchState | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let left = false;
    setState(null);
    setFailed(false);
    hall.takeApart(part, station, unit, (now) => { if (!left) setState(now); }).catch((error: unknown) => {
      console.warn('[museum]', error);
      if (!left) setFailed(true);
    });
    return () => { left = true; };
  }, [hall, part, station, unit]);
  // Leaving the page or changing the machine: everything goes back in its place.
  useEffect(() => () => hall.bench.close(), [hall]);

  const { bench } = hall;
  // The machine is drawn in what the panel leaves free, beside it or above it.
  const panel = useRef<HTMLElement>(null);
  useEffect(() => {
    const measure = () => {
      const { left, top, height } = panel.current!.getBoundingClientRect();
      const aside = height > window.innerHeight * 0.75 && left > window.innerWidth / 3;
      bench.covered = aside ? { right: window.innerWidth - left, bottom: 0 } : { right: 0, bottom: window.innerHeight - top };
      hall.redraw();
    };
    const watching = new ResizeObserver(measure);
    watching.observe(panel.current!);
    window.addEventListener('resize', measure);
    return () => {
      watching.disconnect();
      window.removeEventListener('resize', measure);
    };
  }, [bench, hall]);
  const last = state?.steps.length ?? 0;
  const chosen = state?.parts.find(({ id }) => id === state.part);
  const step = Math.ceil((state?.at ?? 0) - 1e-3);
  return (
    <section ref={panel} className="museum-apart" aria-label={`Taking apart: ${name}`}>
      <header>
        <h1>{name}</h1>
        {units.length > 1 && (
          <div className="museum-modes" role="group" aria-label="What to open">
            {units.map((one) => (
              <button key={one.unit} type="button" aria-pressed={one === unit} onClick={() => setUnit(one)}>{one.name}</button>
            ))}
          </div>
        )}
        <button type="button" className="museum-button" onClick={onClose}>Done</button>
      </header>
      {state ? (
        <>
          <p className="museum-apart-words" aria-live="polite">
            {chosen ? <><b>{chosen.name}.</b> {chosen.note}</>
              : <><b>{step ? `${step}/${last} ${state.steps[step - 1]}.` : 'All in one piece.'}</b> Tap a part to see what it is. Drag to turn, scroll or pinch to zoom.</>}
          </p>
          <div className="museum-apart-steps">
            <button type="button" className="museum-button" disabled={state.goal <= 0} onClick={() => bench.step(-1)}>Back</button>
            <input
              type="range" min={0} max={last} step={0.01} value={state.at} aria-label="How far it is taken apart"
              aria-valuetext={step ? state.steps[step - 1] : 'All in one piece'}
              onChange={({ target }) => bench.jump(Number(target.value))}
            />
            <button type="button" className="museum-button" disabled={state.goal >= last} onClick={() => bench.step(1)}>Next step</button>
          </div>
          <div className="museum-apart-steps">
            <button type="button" className="museum-button" onClick={() => bench.to(state.goal >= last ? 0 : last)}>
              {state.goal >= last ? 'Put it together' : 'Take it all apart'}
            </button>
            <select className="museum-button" aria-label="Find a part" value={state.part ?? ''} onChange={({ target }) => bench.choose(target.value || null)}>
              <option value="">Find a part…</option>
              {state.parts.map(({ id, name: called }) => <option key={id} value={id}>{called}</option>)}
            </select>
          </div>
        </>
      ) : <p className="museum-apart-words" role="status">{failed ? 'The parts did not load. Close this and try again.' : 'Fetching the parts…'}</p>}
    </section>
  );
}
