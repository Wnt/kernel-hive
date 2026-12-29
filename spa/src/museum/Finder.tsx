import { yearOn } from './exhibits';
import { useEffect, useMemo, useRef, useState } from 'react';
import { publicAssetUrl } from '../data/publicAssetUrl';
import type { EnrichedVM } from '../types';
import { findMachines } from './finderSearch';
import { inOrder, type Stop, type Tour } from './hall/tour';

const touch = window.matchMedia('(pointer: coarse)').matches;
interface Row { key: string; vm: EnrichedVM; year: number | string; stop: Stop | null; aside?: string }

/** The way to any machine: every room with its machines, and a search through them all. */
export default function Finder({ tour, lineup, part, here, onRoom, onGo, onElsewhere, onClose }: {
  tour: Tour;
  /** Every machine there is to see, with or without a station. */
  lineup: EnrichedVM[];
  /** The room whose machines are shown. */
  part: number;
  /** The station the visitor is at. */
  here: string | null;
  onRoom: (stop: Stop) => void;
  onGo: (stop: Stop) => void;
  /** A station newer than the last bake has no place in the hall; it still opens. */
  onElsewhere: (station: string) => void;
  onClose: () => void;
}) {
  const [words, setWords] = useState('');
  const { inRooms, placeless } = useMemo(() => {
    const row = (vm: EnrichedVM, stop: Stop | null): Row => ({ key: stop?.key ?? vm.id, vm, stop, year: yearOn(vm) });
    const known = new Map(lineup.map((vm) => [vm.id, vm]));
    const yearOf = (id: string) => known.get(id)?.era_year ?? known.get(id)?.year;
    const rows = tour.parts.flatMap((room, i) => inOrder(room, yearOf).flatMap((id) => {
      const stop = tour.stops.find((one) => one.part === i && one.station === id);
      return stop ? [row(known.get(id)!, stop)] : [];
    }));
    const placed = new Set(rows.map(({ vm }) => vm.id));
    return { inRooms: rows, placeless: lineup.filter(({ id }) => !placed.has(id)).map((vm) => row(vm, null)) };
  }, [lineup, tour]);
  const wanted = words.trim();
  const machineOf = ({ vm, stop }: Row) => stop && tour.parts[stop.part].machines.find(({ id }) => id === vm.id)?.machine;
  // A highlight of the hall is found in the room of its era.
  const shown = wanted ? findMachines([...inRooms.filter(({ stop }) => stop?.part), ...placeless], wanted, (row) => machineOf(row) || undefined)
    : [...inRooms.filter(({ stop }) => stop?.part === part), ...part ? [] : placeless];
  const choose = ({ vm, stop }: Row) => { if (stop) onGo(stop); else onElsewhere(vm.id); };

  const search = useRef<HTMLInputElement>(null);
  const panel = useRef<HTMLElement>(null);
  // On a phone the keyboard would hide the list before one has seen it.
  useEffect(() => (touch ? panel : search).current?.focus({ preventScroll: true }), []);
  const rooms = useRef<HTMLElement>(null);
  useEffect(() => {
    rooms.current?.children[part]?.scrollIntoView({ inline: 'center', block: 'nearest' });
  }, [part]);
  return (
    <section ref={panel} className="museum-list" aria-label="Find a machine" tabIndex={-1}>
      <form
        role="search"
        onSubmit={(event) => {
          event.preventDefault();
          if (wanted && shown.length) choose(shown[0]);
        }}
      >
        <input
          ref={search} type="search" value={words} placeholder="Find a machine" aria-label="Find a machine"
          autoComplete="off" enterKeyHint="go" onChange={({ target }) => setWords(target.value)}
        />
        <button type="button" className="museum-close" aria-label="Close" onClick={onClose}>×</button>
      </form>
      {!wanted && (
        <nav className="museum-eras" aria-label="Rooms" ref={rooms}>
          {tour.parts.map((one, i) => (
            <button
              key={one.file}
              type="button"
              style={{ '--era': one.color ?? undefined } as React.CSSProperties}
              aria-pressed={part === i}
              onClick={() => onRoom(tour.stops.find((each) => each.part === i)!)}
            >
              {i ? one.label : 'Hall'}
            </button>
          ))}
        </nav>
      )}
      <ul>
        {shown.map((row) => (
          <li key={row.key}>
            <button type="button" aria-current={row.vm.id === here || undefined} onClick={() => choose(row)}>
              <img src={publicAssetUrl(`/posters/${row.vm.id}/desktop.webp`)} alt="" loading="lazy" />
              <span>
                <b>{row.vm.displayName}</b>
                {[row.year, row.aside, row.stop ? '' : 'not in the hall yet'].filter(Boolean).join(', ')}
              </span>
            </button>
          </li>
        ))}
        {!shown.length && <li className="museum-none">No machine by that name</li>}
      </ul>
    </section>
  );
}
