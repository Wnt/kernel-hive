import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { useMuseum } from '../state/store';
import FloorPlan from './FloorPlan';
import type { Stop, Tour } from './hall/engine';

/** Everything around the picture: where am I, what is this, open it, move on. */
export default function VisitPanel({ tour, stop, part, waiting, onGo, onStep, onEnter }: {
  tour: Tour;
  /** null while strolling about on one's own. */
  stop: Stop | null;
  part: number;
  waiting: boolean;
  onGo: (stop: Stop) => void;
  onStep: (by: 1 | -1) => void;
  onEnter: (station: string) => void;
}) {
  const lineup = useMuseum((state) => state.listedVms);
  const [planOpen, setPlanOpen] = useState(() => window.innerWidth >= 1000);
  const machines = useMemo(() => {
    const shown = new Map(tour.stops.flatMap((one) => (one.station && one.part ? [[one.station, one] as const] : [])));
    return lineup.flatMap((vm) => {
      const at = shown.get(vm.id);
      return at ? [{ vm, at }] : [];
    }).sort((a, b) => a.vm.displayName.localeCompare(b.vm.displayName));
  }, [lineup, tour]);
  // A station newer than the last bake has no place in the hall; it still opens.
  const placeless = useMemo(() => {
    const shown = new Set(machines.map((one) => one.vm.id));
    return lineup.filter(({ id }) => !shown.has(id));
  }, [lineup, machines]);
  const { label } = tour.parts[part];
  const count = tour.stops.filter((one) => one.part === part && one.station).length;
  const vm = stop?.station ? lineup.find(({ id }) => id === stop.station) : undefined;
  const hardware = tour.parts[part].machines.find(({ id }) => id === stop?.station)?.machine;
  const kicker = vm ? [hardware === vm.displayName ? null : hardware, vm.era_year ?? vm.year, part ? null : label]
    .filter(Boolean).join(' · ') : part ? `${count} machines` : 'Kernel Hive';
  const text = waiting ? 'Opening the room…'
    : vm ? vm.blurb
      : part ? 'Walk on to see them one by one, or click any machine.'
        : `${machines.length} machines in ${tour.parts.length - 1} rooms, by year. Walk on, click a machine or the floor, or pick a room.`;
  return (
    <>
      <nav className="museum-bar" aria-label="Museum">
        <Link className="museum-button" to="/">← Grid</Link>
        <div className="museum-eras">
          {tour.parts.map((one, i) => (
            <button
              key={one.file}
              type="button"
              aria-pressed={part === i}
              onClick={() => onGo(tour.stops.find((each) => each.part === i)!)}
            >
              {i ? one.label : 'Hall'}
            </button>
          ))}
        </div>
        <select
          className="museum-button"
          aria-label="Go to a machine"
          value={vm?.id ?? ''}
          onChange={({ target }) => {
            const found = machines.find((one) => one.vm.id === target.value);
            if (found) onGo(found.at);
            else onEnter(target.value);
          }}
        >
          <option value="" disabled>Find a machine…</option>
          {machines.map((one) => (
            <option key={one.vm.id} value={one.vm.id}>{`${one.vm.displayName} (${one.vm.era_year ?? one.vm.year})`}</option>
          ))}
          {placeless.length > 0 && (
            <optgroup label="Not in the hall yet">
              {placeless.map(({ id, displayName }) => <option key={id} value={id}>{displayName}</option>)}
            </optgroup>
          )}
        </select>
      </nav>

      <section className="museum-card" aria-live="polite">
        <button type="button" className="museum-step" aria-label="Previous" onClick={() => onStep(-1)}>‹</button>
        <div className="museum-card-body">
          <p className="museum-kicker">{kicker}</p>
          <h1>{vm?.displayName ?? label}</h1>
          {text && <p className="museum-blurb">{text}</p>}
          {vm && (
            <button type="button" className="museum-open" onClick={() => onEnter(vm.id)}>Use this machine</button>
          )}
        </div>
        <button type="button" className="museum-step" aria-label="Next" onClick={() => onStep(1)}>›</button>
      </section>

      <aside className="museum-map">
        <button
          type="button"
          className="museum-button"
          aria-expanded={planOpen}
          onClick={() => setPlanOpen((shown) => !shown)}
        >
          Floor plan
        </button>
        {planOpen && <FloorPlan tour={tour} stop={stop} part={part} onGo={onGo} />}
      </aside>
    </>
  );
}
