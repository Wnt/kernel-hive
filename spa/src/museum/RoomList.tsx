import { useEffect, useMemo, useRef } from 'react';
import { publicAssetUrl } from '../data/publicAssetUrl';
import { useMuseum } from '../state/store';
import type { Stop, Tour } from './hall/engine';

/** Every machine of one room with its picture; choosing one walks there. */
export default function RoomList({ tour, part, here, onGo, onClose }: {
  tour: Tour;
  part: number;
  /** The station the visitor is at. */
  here: string | null;
  onGo: (stop: Stop) => void;
  onClose: () => void;
}) {
  const lineup = useMuseum((state) => state.listedVms);
  const { label, color } = tour.parts[part];
  const machines = useMemo(() => tour.stops.flatMap((stop) => {
    const vm = stop.part === part && lineup.find(({ id }) => id === stop.station);
    const opens = Boolean(tour.parts[part].machines.find(({ id }) => id === stop.station)?.open);
    return vm ? [{ vm, stop, opens, year: vm.era_year ?? vm.year }] : [];
  }).sort((a, b) => Number(a.year) - Number(b.year) || a.vm.displayName.localeCompare(b.vm.displayName)), [lineup, part, tour]);
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => heading.current?.focus({ preventScroll: true }), [part]);
  return (
    <section className="museum-list" aria-labelledby="museum-list-title" style={{ '--era': color ?? undefined } as React.CSSProperties}>
      <header>
        <div>
          <h2 id="museum-list-title" ref={heading} tabIndex={-1}>{part ? label : 'Highlights in the hall'}</h2>
          <p>{part ? `${machines.length} machines in this room` : 'Each stands in the room of its era too'}</p>
        </div>
        <button type="button" className="museum-close" aria-label="Close the list" onClick={onClose}>×</button>
      </header>
      <ul>
        {machines.map(({ vm, stop, opens, year }) => (
          <li key={stop.key}>
            <button type="button" aria-current={vm.id === here || undefined} onClick={() => onGo(stop)}>
              <img src={publicAssetUrl(`/posters/${vm.id}/desktop.webp`)} alt="" loading="lazy" />
              <span>
                <b>{vm.displayName}</b>
                {opens ? `${year}, can be taken apart` : year}
              </span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
