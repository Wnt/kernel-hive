import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useMuseum } from '../state/store';
import { Hall, loadTour, type Stop, type Tour } from './hall/engine';
import { HallMissing } from './hall/files';
import { watchStation } from './hall/liveStream';
import { beginHallEpisode, endHallEpisode, noteHallApproach, noteHallOpen } from './hallEngagement';
import { listenToHall } from './input';
import VisitPanel from './VisitPanel';
import './museum.css';

// ============================================================================
//  /museum — the walkable museum
//  ---------------------------------------------------------------------------
//  An entrance hall and a room for each era. The building, where its machines
//  stand and the light on them are made in Blender (blender/halls) and fetched
//  from /hall/<version>/ (hall/files.ts). hall/engine.ts draws them and walks
//  the visitor. This component ties that to the lineup, the address bar, the
//  words on the page and the station whose picture runs on its own screen.
// ============================================================================

/** The visitor stands still this long before a station's stream is opened. */
const DWELL_MS = 1200;
const ENTRANCE = 'aula';

export default function MuseumView() {
  // The ANNOUNCED lineup only: a soft-hidden station is not shown.
  const lineup = useMuseum((state) => state.listedVms);
  const listed = useMemo(() => new Set(lineup.map(({ id }) => id)), [lineup]);
  const [tour, setTour] = useState<Tour | null>(null);
  const [error, setError] = useState<unknown>(null);
  useEffect(() => {
    beginHallEpisode();
    return endHallEpisode;
  }, []);
  useEffect(() => {
    if (!listed.size) return undefined;
    let left = false;
    loadTour(listed).then(
      (loaded) => { if (!left) setTour(loaded); },
      (reason: unknown) => { if (!left) setError(reason); },
    );
    return () => { left = true; };
  }, [listed]);
  if (error) return <Closed error={error} />;
  if (!tour) return <div className="grid-empty">Opening the museum…</div>;
  return <Visit tour={tour} listed={listed} onError={setError} />;
}

function Closed({ error }: { error: unknown }) {
  return (
    <div className="grid-empty museum-closed" role="alert">
      <p>
        {error instanceof HallMissing
          ? 'The 3D museum is not set up on this server. Every machine is still in the grid.'
          : 'The 3D museum did not load. Reload the page to try again.'}
      </p>
      <Link to="/">Go to the grid</Link>
    </div>
  );
}

function Visit({ tour, listed, onError }: {
  tour: Tour;
  listed: ReadonlySet<string>;
  onError: (error: unknown) => void;
}) {
  const lineup = useMuseum((state) => state.listedVms);
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const { stops } = tour;
  const canvas = useRef<HTMLCanvasElement>(null);
  const hall = useRef<Hall | null>(null);
  const [open, setOpen] = useState(false);
  const [state, setState] = useState({ part: 0, arrived: false, waiting: false });
  // Strolling about, the visitor is at no stop until the tour is picked up again.
  const [strolling, setStrolling] = useState(false);

  // The address bar is the source of truth, so reload and Back land on the spot.
  const wanted = params.get('at') ?? ENTRANCE;
  const stop = stops.find(({ key }) => key === wanted)
    ?? stops.find(({ station }) => station === wanted) ?? stops[0];
  const first = useRef(stop);

  useEffect(() => {
    const made = new Hall(canvas.current!, tour, listed, { onMove: setState, onError: (error) => console.warn('[museum]', error) });
    hall.current = made;
    if (import.meta.env.DEV) Object.assign(window, { __museumHall: made });
    made.open(first.current).then(() => setOpen(true), onError);
    return () => {
      hall.current = null;
      setOpen(false);
      made.dispose();
    };
  }, [listed, onError, tour]);

  const walked = useRef(first.current);
  useEffect(() => {
    if (!open || walked.current === stop) return;
    walked.current = stop;
    hall.current?.go(stop);
  }, [open, stop]);

  const go = useCallback((next: Stop) => {
    setStrolling(false);
    // Coming back from a stroll the address may not change at all.
    if (walked.current === next) hall.current?.go(next);
    setParams((current) => {
      const updated = new URLSearchParams(current);
      if (next.key === ENTRANCE) updated.delete('at');
      else updated.set('at', next.key);
      return updated;
    }, { replace: true });
  }, [setParams]);
  const step = useCallback((by: 1 | -1) => {
    go(stops[(stops.indexOf(stop) + by + stops.length) % stops.length]);
  }, [go, stop, stops]);
  const enter = useCallback((station: string) => {
    // Before the navigate: it unmounts the museum, and the episode has to know
    // the machine was opened before it settles its counts.
    noteHallOpen(station);
    navigate(`/os/${station}`, { state: { fromMuseum: true } });
  }, [navigate]);

  const here = !strolling && state.arrived ? stop : null;
  useEffect(() => {
    if (!open || !canvas.current || !hall.current) return undefined;
    return listenToHall(canvas.current, hall.current, {
      step,
      home: () => go(stops[0]),
      enter: () => { if (here?.station) enter(here.station); },
      // First click walks to a machine; a click on the one in front opens it.
      choose: (chosen) => {
        if (chosen === here && chosen.station) enter(chosen.station);
        else go(chosen);
      },
      stroll: () => setStrolling(true),
    });
  }, [enter, go, here, open, step, stops]);

  const station = open && here ? here.station : null;
  const vm = lineup.find(({ id }) => id === station);
  const part = here?.part ?? 0;
  useEffect(() => {
    if (!vm) return undefined;
    let stop = () => {};
    const timer = window.setTimeout(() => {
      noteHallApproach(vm.id);
      stop = watchStation(vm, {
        onPicture: (picture) => hall.current?.show(part, vm.id, picture),
        onFrame: () => hall.current?.redraw(),
      });
    }, DWELL_MS);
    return () => {
      window.clearTimeout(timer);
      stop();
    };
  }, [part, vm]);

  return (
    <div className="museum">
      <canvas ref={canvas} aria-label="3D view of the museum" />
      {!open && <div className="museum-loading grid-empty">Opening the museum…</div>}
      <VisitPanel
        tour={tour}
        stop={strolling ? null : stop}
        part={strolling ? state.part : stop.part}
        waiting={state.waiting}
        onGo={go}
        onStep={step}
        onEnter={enter}
      />
    </div>
  );
}
