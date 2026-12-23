import { useEffect, useMemo, useRef } from 'react';
import { Link } from 'react-router-dom';
import { useMuseum } from '../state/store';
import FloorPlan from './FloorPlan';
import type { RuntimeVMManifestEntry } from '../types';
import type { Stop, Thing, Tour } from './hall/engine';

const touch = window.matchMedia('(pointer: coarse)').matches;

/** Everything around the picture: where am I, what is this, open it, move on. */
export default function VisitPanel({
  tour, stop, part, waiting, mouse, thing, listed, planOpen,
  onPlan, onGo, onRoom, onStep, onRead, onUse, drives, onApart, onList, onFree, onTour,
}: {
  tour: Tour;
  /** null while walking freely. */
  stop: Stop | null;
  part: number;
  waiting: boolean;
  mouse: 'held' | 'free' | 'refused';
  /** What the visitor looks at or points to. */
  thing: Thing | null;
  /** The room whose list is open. */
  listed: number | null;
  planOpen: boolean;
  onPlan: () => void;
  onGo: (stop: Stop) => void;
  onRoom: (stop: Stop) => void;
  onStep: (by: 1 | -1) => void;
  onRead: (station: string) => void;
  onUse: (station: string) => void;
  /** Whether this visitor may use a machine. */
  drives: (vm: RuntimeVMManifestEntry) => boolean;
  /** Takes the machine in front apart. */
  onApart: () => void;
  onList: (part: number) => void;
  onFree: () => void;
  onTour: () => void;
}) {
  const lineup = useMuseum((state) => state.listedVms);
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
  const eras = useRef<HTMLElement>(null);
  useEffect(() => {
    eras.current?.children[part]?.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' });
  }, [part]);
  const { label } = tour.parts[part];
  const vm = stop?.station ? lineup.find(({ id }) => id === stop.station) : undefined;
  const machine = tour.parts[part].machines.find(({ id }) => id === stop?.station);
  const hardware = machine?.machine;
  const count = tour.stops.filter((one) => one.part === part && one.station).length;
  const kicker = waiting ? 'Opening the room…'
    : vm ? [hardware === vm.displayName ? null : hardware, vm.era_year ?? vm.year].filter(Boolean).join(', ')
      : part ? `${count} machines` : `${machines.length} machines in ${tour.parts.length - 1} rooms`;
  return (
    <>
      <nav className="museum-bar" aria-label="Museum">
        <Link className="museum-button" to="/">← Grid</Link>
        <div className="museum-modes" role="group" aria-label="How to move">
          <button type="button" aria-pressed={stop !== null} onClick={onTour}>Guided tour</button>
          <button type="button" aria-pressed={stop === null} onClick={onFree}>Walk freely</button>
        </div>
        <select
          className="museum-button"
          aria-label="Go to a machine"
          value={vm?.id ?? ''}
          onChange={({ target }) => {
            target.blur(); // or the next letter would pick another machine
            const found = machines.find((one) => one.vm.id === target.value);
            if (found) onGo(found.at);
            else onUse(target.value);
          }}
        >
          <option value="" disabled>Find a machine…</option>
          {machines.map((one) => (
            <option key={one.vm.id} value={one.vm.id}>{`${one.vm.displayName} (${one.vm.era_year ?? one.vm.year})`}</option>
          ))}
          {placeless.length > 0 && (
            <optgroup label="Elsewhere in the gallery">
              {placeless.map(({ id, displayName }) => <option key={id} value={id}>{displayName}</option>)}
            </optgroup>
          )}
        </select>
        <button type="button" className="museum-button" aria-expanded={planOpen} onClick={onPlan}>Floor plan</button>
        {planOpen && <FloorPlan tour={tour} stop={stop} part={part} onGo={onGo} />}
      </nav>

      {!stop && <span className={`museum-cross${thing ? ' is-on' : ''}`} aria-hidden="true" />}

      <footer className="museum-dock">
        {stop ? (
          <section className="museum-card" aria-live="polite">
            <button type="button" className="museum-step" aria-label="Previous stop" onClick={() => onStep(-1)}>‹</button>
            <div className="museum-card-body">
              <p>{kicker}</p>
              <h1>{vm?.displayName ?? label}</h1>
              <div className="museum-card-doors">
                {vm ? (
                  <>
                    <button type="button" onClick={() => onRead(vm.id)}>Read about it</button>
                    {machine?.open && <button type="button" onClick={onApart}>Take it apart</button>}
                    {drives(vm) && <button type="button" className="is-main" onClick={() => onUse(vm.id)}>Use this machine</button>}
                  </>
                ) : <button type="button" onClick={() => onList(part)}>{part ? 'Machines in this room' : 'Highlights'}</button>}
              </div>
            </div>
            <button type="button" className="museum-step" aria-label="Next stop" onClick={() => onStep(1)}>›</button>
          </section>
        ) : thing ? <Sight tour={tour} thing={thing} onRead={onRead} onUse={onUse} drives={drives} onApart={onApart} onList={onList} />
          : <FreeHint mouse={mouse} label={waiting ? 'Opening the room…' : label} />}
        <nav className="museum-eras" aria-label="Rooms" ref={eras}>
          {tour.parts.map((one, i) => (
            <button
              key={one.file}
              type="button"
              style={{ '--era': one.color ?? undefined } as React.CSSProperties}
              aria-pressed={part === i}
              aria-expanded={listed === i}
              onClick={() => onRoom(tour.stops.find((each) => each.part === i)!)}
            >
              {i ? one.label : 'Hall'}
            </button>
          ))}
        </nav>
      </footer>
    </>
  );
}

function FreeHint({ mouse, label }: { mouse: 'held' | 'free' | 'refused'; label: string }) {
  return (
    <p className="museum-hint">
      <b>{label}</b>
      {touch ? 'Pull the knob to walk, swipe to look round, tap a machine to use it.'
        : mouse === 'held' ? (
          <span>
            <kbd>W A S D</kbd> or arrows walk · <kbd>Shift</kbd> run · <kbd>L</kbd> machines in this room · <kbd>Esc</kbd> free the mouse
          </span>
        ) : mouse === 'refused' ? 'This browser keeps the mouse to itself here: drag to look round. W A S D or the arrows walk, Esc goes back to the tour.'
          : 'Click the picture to look round with the mouse. Esc goes back to the tour.'}
    </p>
  );
}

/** What is in the middle of the picture, and what can be done with it. */
function Sight({ tour, thing, onRead, onUse, drives, onApart, onList }: {
  tour: Tour;
  thing: Thing;
  onRead: (station: string) => void;
  onUse: (station: string) => void;
  /** Whether this visitor may use a machine. */
  drives: (vm: RuntimeVMManifestEntry) => boolean;
  /** Takes the machine in front apart. */
  onApart: () => void;
  onList: (part: number) => void;
}) {
  const lineup = useMuseum((state) => state.listedVms);
  const vm = thing.kind !== 'board' ? lineup.find(({ id }) => id === thing.station) : undefined;
  const opens = vm && tour.parts[thing.part].machines.find(({ id }) => id === vm.id)?.open;
  return (
    <div className="museum-sight" aria-live="polite">
      <b>{vm ? `${vm.displayName}, ${vm.era_year ?? vm.year}` : tour.parts[thing.part].label}</b>
      <span>
        {vm ? (
          <>
            {thing.kind === 'machine' && drives(vm) && (
              <button type="button" onClick={() => onUse(vm.id)}>{!touch && <kbd>Click</kbd>} Use this machine</button>
            )}
            <button type="button" onClick={() => onRead(vm.id)}>{!touch && <kbd>E</kbd>} Read about it</button>
            {opens && <button type="button" onClick={onApart}>{!touch && <kbd>O</kbd>} Take it apart</button>}
          </>
        ) : <button type="button" onClick={() => onList(thing.part)}>{!touch && <kbd>E</kbd>} Machines in this room</button>}
      </span>
    </div>
  );
}
