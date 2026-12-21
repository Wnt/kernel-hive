import { useCallback, useEffect, useRef, useState } from 'react';
import type { RefObject } from 'react';
import type { StreamControlHandle } from '../../../three/useStreamControl';
import type { DemoProgram, Launcher } from '../../../types';
import { demoProgramFor, launchersFor } from '../../../data/demoPrograms';
import { keyboardFor } from '../../../data/keyboards';
import { typeDemoProgram, typeLauncher } from './typeDemoProgram';
import type { DemoTypist } from './typeDemoProgram';
import { keywordMachineFor, transcodeLine } from '../../typein/keywordEntry';

// ---------------------------------------------------------------------------
//  useDemoProgram — stage-menu state for "type in a demo program".
//
//  Which stations have one is DATA (registry demoProgram → data/demoPrograms.ts),
//  never an id check here: a station without a listing simply gets no menu row.
//
//  The same goes for launchers (registry launchers): rows that open the guest's
//  command box and type a command into it. They share the one busy state, so a
//  listing and a launcher can never key into the guest at the same time.
//
//  States mirror useRestoreFlow's busy/err vocabulary, so the menu row can be
//  disabled while typing and cannot double-fire.
// ---------------------------------------------------------------------------

export type DemoState = 'idle' | 'typing' | 'err';

const NO_LAUNCHERS: readonly Launcher[] = [];

export function useDemoProgram({
  osId, streamable, controlRef,
}: {
  osId: string;
  streamable: boolean;
  controlRef: RefObject<StreamControlHandle | null>;
}): {
  program: DemoProgram | undefined;
  launchers: readonly Launcher[];
  state: DemoState;
  typeIn: () => void;
  launch: (index: number) => void;
} {
  const program = streamable ? demoProgramFor(osId) : undefined;
  const launchers = streamable ? launchersFor(osId) : NO_LAUNCHERS;
  const [state, setState] = useState<DemoState>('idle');
  // Flipped on unmount so an in-flight typing loop stops keying into a torn-down
  // session instead of running to completion against a dead handle.
  const goneRef = useRef(false);
  // Authoritative re-entry guard: the menu row is disabled while typing, but a
  // second click must not be able to interleave two listings either way.
  const busyRef = useRef(false);
  useEffect(() => () => { goneRef.current = true; }, []);

  // Every typing job goes through here: one at a time, the visitor's own keys
  // held back for its duration.
  const run = useCallback((job: (handle: DemoTypist) => Promise<boolean>) => {
    if (busyRef.current) return;
    const handle = controlRef.current;
    if (!handle) { setState('err'); return; }
    busyRef.current = true;
    const resumeKeys = handle.holdKeyboard();
    setState('typing');
    void job(handle)
      .then(() => { if (!goneRef.current) setState('idle'); })
      .catch(() => { if (!goneRef.current) setState('err'); })
      .finally(() => { resumeKeys(); busyRef.current = false; });
  }, [controlRef]);

  const typeIn = useCallback(() => {
    if (!program) return;
    // A keyword-entry machine's demo is ASCII BASIC, typed as key chords.
    const keywords = keywordMachineFor(osId);
    const chords = keywords ? (line: string) => transcodeLine(line, keywords).chords : undefined;
    run((handle) => typeDemoProgram({
      program, handle, keyboard: keyboardFor(osId), chords, cancelled: () => goneRef.current,
    }));
  }, [program, osId, run]);

  const launch = useCallback((index: number) => {
    const launcher = launchers[index];
    if (!launcher) return;
    run((handle) => typeLauncher({ launcher, handle, cancelled: () => goneRef.current }));
  }, [launchers, run]);

  return { program, launchers, state, typeIn, launch };
}
