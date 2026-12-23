import { useEffect, useState } from 'react';
import type { useLiveStream } from '../three/useLiveStream';
import { LOCAL_KEYS_ATTR } from '../ui/grid/StreamView/keyboardLock';

/** A sleeping machine wakes sooner than this. */
const SLOW_MS = 8000;

/** What the machine one sits at is doing until its picture runs. */
export default function Waiting({ phase, onRetry }: { phase: ReturnType<typeof useLiveStream>['phase']; onRetry: () => void }) {
  const live = phase === 'live';
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    setSlow(false);
    if (live) return undefined;
    const timer = window.setTimeout(() => setSlow(true), SLOW_MS);
    return () => window.clearTimeout(timer);
  }, [live]);
  if (live) return null;
  if (phase === 'error') {
    return (
      <p className="museum-pill" role="alert">
        This machine is not running right now.
        <button {...{ [LOCAL_KEYS_ATTR]: '' }} type="button" onClick={onRetry}>Try again</button>
      </p>
    );
  }
  return (
    <p className="museum-pill is-waiting" role="status">
      {slow ? 'Still waiting. A sleeping machine can take half a minute.' : 'Waking the machine…'}
    </p>
  );
}
