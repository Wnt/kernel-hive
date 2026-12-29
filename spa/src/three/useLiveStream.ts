import { useEffect } from 'react';
import type { OSBinding } from './archetypeRegistry';
import {
  useStreamhostSession,
  type StreamSessionOptions,
  type StreamSessionResult,
} from './useStreamhostSession';
import { streamhostSignalFor } from './streamSignal';
import { useTurn, type Turn } from './useTurn';

// ============================================================================
//  useLiveStream — shared hook for the grid's live streamhost transport
//  ---------------------------------------------------------------------------
//  Opens a station's media/control session. Showcase bindings remain inactive.
//  While it is somebody else's turn at the station (useTurn) there is none.
// ============================================================================

export function useLiveStream(
  binding: OSBinding | undefined,
  active: boolean,
  options?: StreamSessionOptions,
): StreamSessionResult & { turn: Turn } {
  const wantStream = binding?.transport === 'streamhost';
  const signal = binding ? streamhostSignalFor(binding) : '';
  const turn = useTurn(signal, active && wantStream);
  const session = useStreamhostSession(signal, active && wantStream && !turn.blocked, {
    ...options,
    osId: binding?.osId,
  });
  const { blocked, pictured } = turn;
  const shown = !blocked && session.phase === 'live';
  useEffect(() => { if (shown) pictured(); }, [shown, pictured]);
  // The closed session keeps its last words, which are not what the visitor waits for.
  return turn.blocked ? { ...session, phase: 'idle', message: '', control: null, stream: null, turn } : { ...session, turn };
}
