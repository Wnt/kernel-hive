import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import FloorPlan from './FloorPlan';
import type { Museum } from './plan';
import { AULA, neighbour, placeRoom, resolvePlace, roomPlace } from './visit';

/** Everything around the picture: where am I, what is this, open it, move on. */
export default function VisitPanel({
  museum,
  route,
  at,
  blurbs,
  onGo,
  onOpen,
}: {
  museum: Museum;
  route: readonly string[];
  at: string;
  blurbs: ReadonlyMap<string, string>;
  onGo: (at: string) => void;
  onOpen: (tileId: string) => void;
}) {
  const [planOpen, setPlanOpen] = useState(() => window.innerWidth >= 1000);
  const place = resolvePlace(museum, at);
  const currentRoom = placeRoom(museum, at);
  const machines = useMemo(
    () => [...museum.stations].sort((a, b) =>
      a.entry.displayName.localeCompare(b.entry.displayName)),
    [museum],
  );
  const heading = place.kind === 'stop' ? place.stop.entry.displayName
    : place.kind === 'room' ? place.room.label : 'Entrance hall';
  const kicker = place.kind === 'stop'
    ? `${place.stop.entry.era_year} · ${currentRoom?.label ?? 'Entrance hall'}`
    : place.kind === 'room' ? `${place.room.stations.length} machines` : 'Kernel Hive';
  const text = place.kind === 'stop' ? blurbs.get(place.stop.entry.id)
    : place.kind === 'room' ? 'Walk on to see them one by one, or click any machine.'
      : `${museum.stations.length} machines in ${museum.rooms.length} rooms, by year. Walk on, click a machine, or pick a room.`;
  return (
    <>
      <nav className="museum-bar" aria-label="Museum">
        <Link className="museum-button" to="/">← Grid</Link>
        <div className="museum-eras">
          <button type="button" aria-pressed={at === AULA} onClick={() => onGo(AULA)}>Hall</button>
          {museum.rooms.map((room) => (
            <button
              key={room.key}
              type="button"
              aria-pressed={currentRoom === room}
              onClick={() => onGo(roomPlace(room))}
            >
              {room.label}
            </button>
          ))}
        </div>
        <select
          className="museum-button"
          aria-label="Go to a machine"
          value={place.kind === 'stop' ? place.stop.entry.id : ''}
          onChange={(event) => onGo(event.target.value)}
        >
          <option value="" disabled>Find a machine…</option>
          {machines.map(({ key, entry }) => (
            <option key={key} value={key}>{`${entry.displayName} (${entry.era_year})`}</option>
          ))}
        </select>
      </nav>

      <section className="museum-card" aria-live="polite">
        <button
          type="button"
          className="museum-step"
          aria-label="Previous"
          onClick={() => onGo(neighbour(route, at, -1))}
        >
          ‹
        </button>
        <div className="museum-card-body">
          <p className="museum-kicker">{kicker}</p>
          <h1>{heading}</h1>
          {text && <p className="museum-blurb">{text}</p>}
          {place.kind === 'stop' && (
            <button
              type="button"
              className="museum-open"
              onClick={() => onOpen(place.stop.entry.id)}
            >
              Use this machine
            </button>
          )}
        </div>
        <button
          type="button"
          className="museum-step"
          aria-label="Next"
          onClick={() => onGo(neighbour(route, at, 1))}
        >
          ›
        </button>
      </section>

      <aside className="museum-map">
        <button
          type="button"
          className="museum-button"
          aria-expanded={planOpen}
          onClick={() => setPlanOpen((open) => !open)}
        >
          Floor plan
        </button>
        {planOpen && <FloorPlan museum={museum} at={at} onGo={onGo} />}
      </aside>
    </>
  );
}
