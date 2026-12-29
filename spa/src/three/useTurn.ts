import { useCallback, useEffect, useRef, useState } from 'react';
import { useSession } from '../data/SessionContext';
import { blocks, FREE, nextAskMs, readTurn, turnStation, type TurnState } from './turnState';

export interface Turn {
  now: TurnState;
  /** Kept from the machine: no stream is opened. */
  blocked: boolean;
  /** The visitor's own press for a turn, or for a place in the line. */
  join: () => void;
  /** The machine's picture is on the page: the turn is kept (serve/turns.py, PICTURE_SECS). */
  pictured: () => void;
}

/**
 * One's turn at a station, asked for as long as the page is open at it. A visitor
 * may start until the server says otherwise, so with turns switched off nobody
 * waits for this answer.
 */
export function useTurn(signal: string, wanted: boolean): Turn {
  const { role } = useSession();
  const station = wanted && role !== 'anon' ? turnStation(signal) : null;
  const [said, setSaid] = useState<{ station: string; turn: TurnState } | null>(null);
  const picture = useRef(false);
  const ask = useRef<(what: 'here' | 'join') => void>(() => {});

  useEffect(() => {
    picture.current = false;
    if (!station) return undefined;
    let timer = 0;
    let latest = 0;
    let stopped = false;
    const post = (what: string) => JSON.stringify({
      station, do: what, hidden: document.visibilityState === 'hidden', picture: picture.current,
    });
    const beacon = (what: string) => { navigator.sendBeacon?.('/turn', new Blob([post(what)], { type: 'application/json' })); };
    const send = async (what: 'here' | 'join') => {
      window.clearTimeout(timer);
      const mine = ++latest;
      let turn: TurnState | null = null;
      try {
        const response = await fetch('/turn', {
          method: 'POST', headers: { 'Content-Type': 'application/json' }, body: post(what), credentials: 'same-origin', cache: 'no-store',
        });
        if (response.ok) turn = readTurn(await response.json());
        else if (response.status === 404) turn = FREE;
      } catch {
        // The connection is away for a moment, and what was said last still holds.
      }
      if (stopped || mine !== latest) return;
      if (turn) setSaid({ station, turn });
      timer = window.setTimeout(() => void send('here'), nextAskMs(turn ?? FREE));
    };
    ask.current = (what) => void send(what);
    const leave = () => beacon('leave');
    const back = (event: PageTransitionEvent) => { if (event.persisted) void send('here'); };
    const look = () => {
      if (document.visibilityState === 'visible') void send('here');
      else if (!picture.current) beacon('here'); // a hidden page is not waited for, and may be put to sleep now
    };
    window.addEventListener('pagehide', leave);
    window.addEventListener('pageshow', back);
    document.addEventListener('visibilitychange', look);
    void send('here');
    return () => {
      stopped = true;
      window.clearTimeout(timer);
      window.removeEventListener('pagehide', leave);
      window.removeEventListener('pageshow', back);
      document.removeEventListener('visibilitychange', look);
      leave();
    };
  }, [station]);

  const join = useCallback(() => ask.current('join'), []);
  const pictured = useCallback(() => {
    if (picture.current) return;
    picture.current = true;
    ask.current('here');
  }, []);
  const now = station && said?.station === station ? said.turn : FREE;
  return { now, blocked: blocks(now), join, pictured };
}
