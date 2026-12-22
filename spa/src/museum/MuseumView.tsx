import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Canvas } from '@react-three/fiber';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { AgXToneMapping, PCFShadowMap } from 'three';
import { beginHallEpisode, endHallEpisode, noteHallOpen } from '../scene/hallEngagement';
import ScreenTierManager from '../scene/ScreenTierManager';
import { useMuseum } from '../state/store';
import { HIGHLIGHT_IDS } from './highlights';
import { planMuseum, type Museum } from './plan';
import Building from './Building';
import VisitorRig from './VisitorRig';
import VisitPanel from './VisitPanel';
import { AULA, itinerary, neighbour, resolvePlace, useVisit } from './visit';
import './museum.css';

// ============================================================================
//  /museum/next — the new 3D museum
//  ---------------------------------------------------------------------------
//  plan.ts lays the building out from the listed lineup, walk.ts knows where to
//  stand and how to get there, visit.ts holds where the visitor is. Everything
//  drawn is derived from those. The machines themselves come from ../scene
//  (machines.ts and MachineAssembly), so a model can be replaced there without
//  touching the building.
// ============================================================================

const WHEEL_STEP = 60;
const WHEEL_REST_MS = 420;

export default function MuseumView() {
  // The ANNOUNCED lineup only: a soft-hidden station gets no desk.
  const lineup = useMuseum((state) => state.listedVms);
  const museum = useMemo(
    () => (lineup.length > 0 ? planMuseum(lineup, HIGHLIGHT_IDS) : null),
    [lineup],
  );
  useEffect(() => {
    beginHallEpisode();
    return endHallEpisode;
  }, []);
  if (!museum) return <div className="grid-empty">Loading the collection…</div>;
  return <Visit museum={museum} />;
}

function Visit({ museum }: { museum: Museum }) {
  const lineup = useMuseum((state) => state.listedVms);
  const blurbs = useMemo(
    () => new Map(lineup.flatMap((vm) => (vm.blurb ? [[vm.id, vm.blurb] as const] : []))),
    [lineup],
  );
  const route = useMemo(() => itinerary(museum), [museum]);
  const [params, setParams] = useSearchParams();
  const navigate = useNavigate();
  const wanted = params.get('at') ?? AULA;
  const target = route.includes(wanted) ? wanted : AULA;
  const { at, arrived, veiled } = useVisit();
  const root = useRef<HTMLDivElement>(null);

  // The address bar is the source of truth; the store follows it.
  const [entered] = useState(() => {
    useVisit.setState({ at: target, arrived: false, veiled: false });
    return target;
  });
  useEffect(() => useVisit.getState().goTo(target), [target]);
  const place = target === entered && at === AULA ? entered : at;

  const go = useCallback((next: string) => {
    setParams((current) => {
      const updated = new URLSearchParams(current);
      if (next === AULA) updated.delete('at');
      else updated.set('at', next);
      return updated;
    }, { replace: true });
  }, [setParams]);
  const step = useCallback(
    (by: 1 | -1) => go(neighbour(route, useVisit.getState().at, by)),
    [go, route],
  );
  const open = useCallback((tileId: string) => {
    // Before the navigate: it unmounts the museum, and the episode has to know
    // the machine was opened before it settles its counts.
    noteHallOpen(tileId);
    navigate(`/os/${tileId}`, { state: { fromMuseum: true } });
  }, [navigate]);
  /** First click walks to a machine; a click on the one in front opens it. */
  const select = useCallback((key: string) => {
    const now = useVisit.getState();
    const chosen = resolvePlace(museum, key);
    if (key === now.at && now.arrived && chosen.kind === 'stop') open(chosen.stop.entry.id);
    else go(key);
  }, [go, museum, open]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.altKey || event.ctrlKey || event.metaKey) return;
      if (event.target instanceof HTMLElement && event.target.closest('select, input, button, a')
        && !event.key.startsWith('Arrow')) return;
      if (event.target instanceof HTMLSelectElement) return;
      const here = resolvePlace(museum, useVisit.getState().at);
      if (event.key === 'ArrowRight' || event.key === 'ArrowDown') step(1);
      else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') step(-1);
      else if (event.key === 'Enter' && here.kind === 'stop') open(here.stop.entry.id);
      else if (event.key === 'Home') go(AULA);
      else return;
      event.preventDefault();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [go, museum, open, step]);

  useEffect(() => {
    const element = root.current;
    if (!element) return undefined;
    let pulled = 0;
    let restUntil = 0;
    let lastAt = 0;
    const onWheel = (event: WheelEvent) => {
      if (!(event.target instanceof HTMLCanvasElement)) return;
      event.preventDefault();
      const now = performance.now();
      // One notch, or one trackpad flick, is one machine: the flick's long tail
      // keeps extending the rest instead of carrying on down the row.
      if (now < restUntil) {
        if (now - lastAt < 120) restUntil = Math.max(restUntil, now + 120);
        lastAt = now;
        return;
      }
      if (now - lastAt > 300) pulled = 0;
      lastAt = now;
      pulled += event.deltaMode === 1 ? event.deltaY * 24 : event.deltaY;
      if (Math.abs(pulled) < WHEEL_STEP) return;
      step(pulled > 0 ? 1 : -1);
      pulled = 0;
      restUntil = now + WHEEL_REST_MS;
    };
    element.addEventListener('wheel', onWheel, { passive: false });
    return () => element.removeEventListener('wheel', onWheel);
  }, [step]);

  return (
    <div className="museum" ref={root}>
      <Canvas
        frameloop="demand"
        dpr={[1, 1.75]}
        shadows={{ type: PCFShadowMap }}
        gl={{ antialias: true, powerPreference: 'high-performance' }}
        camera={{ fov: 50, near: 0.05, far: 70 }}
        onCreated={({ gl, get }) => {
          if (import.meta.env.DEV) Object.assign(window, { __museumScene: get });
          gl.toneMapping = AgXToneMapping;
          gl.toneMappingExposure = 1.15;
        }}
      >
        <color attach="background" args={['#c9c8c4']} />
        <VisitorRig museum={museum} />
        <ScreenTierManager settled={arrived} />
        <Building museum={museum} at={place} onSelect={select} />
      </Canvas>
      <div className={`museum-veil${veiled ? ' is-shut' : ''}`} aria-hidden="true" />
      <VisitPanel museum={museum} route={route} at={at} blurbs={blurbs} onGo={go} onOpen={open} />
    </div>
  );
}
