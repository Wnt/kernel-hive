import { useEffect, useState } from 'react';
import { FREE, timeLeft, turnWords, type TurnState } from '../../three/turnState';
import type { Turn } from '../../three/useTurn';
import { LOCAL_KEYS_ATTR } from '../grid/StreamView/keyboardLock';
import './turn.css';

/** An answer older than this says nothing about now: the page has lost the server. */
const STALE_SECS = 60;

/** The state as it is by now: the server is asked only every few seconds. */
function useTicking(turn: TurnState): TurnState {
  const [aged, setAged] = useState({ turn, seconds: 0 });
  const seconds = aged.turn === turn ? aged.seconds : 0;
  const counts = turn.state === 'playing' || turn.state === 'ready';
  useEffect(() => {
    if (!counts) return undefined;
    const from = Date.now();
    const timer = window.setInterval(() => setAged({ turn, seconds: Math.round((Date.now() - from) / 1000) }), 1000);
    return () => window.clearInterval(timer);
  }, [counts, turn]);
  if (turn.state === 'playing' && seconds > STALE_SECS) return FREE;
  return counts ? { ...turn, secondsLeft: Math.max(0, turn.secondsLeft - seconds) } : turn;
}

/** Over a machine: whose turn it is when it is not one's own, and how long one's own lasts. */
export default function TurnNotice({ turn, name }: { turn: Turn; name: string }) {
  const now = useTicking(turn.now);
  const ready = now.state === 'ready' && now.secondsLeft > 0;
  // Whoever waits does so in another tab.
  useEffect(() => {
    if (!ready) return undefined;
    const before = document.title;
    document.title = `Your turn: ${name}`;
    return () => { document.title = before; };
  }, [name, ready]);

  const left = timeLeft(now);
  if (left) return <p className="turn-left">{left}</p>;
  const words = turnWords(now, name);
  if (!words) return null;
  return (
    <div className="turn-notice">
      <div className="turn-card" role={ready ? 'alert' : 'status'}>
        <h2>{words.title}</h2>
        <p>{words.text}</p>
        {words.button && <button {...{ [LOCAL_KEYS_ATTR]: '' }} type="button" onClick={turn.join}>{words.button}</button>}
      </div>
    </div>
  );
}
