import { useCallback, useEffect, useRef, type RefObject } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { searchAt, sitsIn } from './address';
import type { Hall } from './hall/engine';
import type { Stop } from './hall/tour';

const LOOK_MS = 100;
/** So long a machine that is used by the keys on its model may take to get them. */
const KEYS_MS = 8000;

/** Whether one can sit down at a machine: `soon` when its keys have not come yet. */
export type Sits = 'now' | 'soon' | 'never';

/**
 * Ties the machine in use to the address: sitting down adds a step to the history and
 * getting up takes it back, and the other way round, Back gets up and Forward or a link
 * sits down.
 */
export function useSeatAddress({ hall, open, stop, stops, walked, seat, sits, sit, stand }: {
  hall: RefObject<Hall | null>;
  open: boolean;
  /** The stop in the address. */
  stop: Stop;
  stops: Stop[];
  /** The stop to which the hall was last told to go. */
  walked: RefObject<Stop>;
  seat: { part: number; station: string } | null;
  sits: (station: string, part: number) => Sits;
  sit: (station: string, part: number) => void;
  stand: () => void;
}) {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const sitting = sitsIn(params.toString());
  const latest = useRef({ seat, sits, sit, stand });
  useEffect(() => { latest.current = { seat, sits, sit, stand }; });

  const leave = useCallback(() => {
    void navigate({ search: searchAt(window.location.search, null) }, { replace: true });
  }, [navigate]);

  /** One sat down there. */
  const satDown = useCallback((part: number, station: string) => {
    const at = stops.find((one) => one.part === part && one.station === station);
    if (!at) return;
    const search = searchAt(window.location.search, at.key, true);
    if (search === window.location.search) return;
    walked.current = at; // one stays where one stands
    void navigate({ search: searchAt(search, at.key) }, { replace: true });
    void navigate({ search }, { state: { satDown: true } });
  }, [navigate, stops, walked]);

  /** One got up. */
  const gotUp = useCallback(() => {
    if (!sitsIn(window.location.search)) return;
    // Who came by a link has no hall behind them in the history.
    const state = window.history.state as { usr?: { satDown?: boolean } | null } | null;
    if (state?.usr?.satDown) void navigate(-1);
    else leave();
  }, [leave, navigate]);

  const asked = sitting ? stop : null;
  useEffect(() => {
    if (!open) return undefined;
    const { seat: there } = latest.current;
    if (there && there.station === asked?.station && there.part === asked.part) return undefined;
    if (there) latest.current.stand();
    if (!asked) return undefined;
    const { station, part } = asked;
    if (!station) { leave(); return undefined; }
    let since = performance.now();
    let sent = false;
    const timer = window.setInterval(() => {
      const made = hall.current;
      if (!made) return;
      const { visitor, ground } = made;
      // They would rather walk.
      if (visitor.push.ahead || visitor.push.right) { window.clearInterval(timer); leave(); return; }
      const there = Math.max(0, ground.part(...visitor.at)) === part;
      if (!there && !sent) { sent = true; made.go(asked); }
      if (!there || visitor.trip) { since = performance.now(); return; }
      const can = latest.current.sits(station, part);
      if (can === 'soon' && performance.now() - since < KEYS_MS) return;
      window.clearInterval(timer);
      // Its card or its own page opens instead, and Back from there must not open it again.
      if (can !== 'now') leave();
      latest.current.sit(station, part);
    }, LOOK_MS);
    return () => window.clearInterval(timer);
  }, [asked, hall, leave, open]);

  return { satDown, gotUp };
}
