// ============================================================================
//  hpm477/sound/soundStore — the printer's sounds on the page
//  ---------------------------------------------------------------------------
//  Polls the activity feed (activity.ts) while the page is visible and the
//  sound is on, feeds the events through the model (schedule.ts) and plays the
//  cues on a WebAudio context (synth.ts).
//
//  Browsers start audio only from a user gesture: the context is made and
//  resumed on the visitor's first pointer or key press anywhere on the page.
//  The sound is ON by default from then on; the visitor's choice (on/off and
//  volume) is kept in localStorage. Hidden page or sound off: no polling, every
//  voice cut, the context suspended; coming back asks for a fresh cursor, so
//  nothing that happened meanwhile is replayed.
//
//  For proofs, `window.__khM477Sound` holds the last cues played (with the
//  event that caused each) and renders any cue list offline (render.ts).
// ============================================================================

import { isHushed, onHush } from '../../../../three/hush';
import { fetchActivity } from './activity';
import { renderCues } from './render';
import { playAt, SoundModel, type ScheduledCue } from './schedule';
import { PrinterSynth } from './synth';

export interface SoundPrefs { on: boolean; volume: number }
export interface SoundView {
  on: boolean;
  volume: number;
  /** On, but the browser has not had a gesture yet: silent until the first click or key. */
  waiting: boolean;
  supported: boolean;
}
export interface SoundPort {
  subscribe(onChange: () => void): () => void;
  snapshot(): SoundView;
  setOn(on: boolean): void;
  setVolume(v: number): void;
}

const KEY = 'kh.hpm477.sound';
export const DEFAULT_PREFS: SoundPrefs = { on: true, volume: 0.6 };
const POLL_MS = 700;
const TICK_MS = 100;
const LOOKAHEAD = 0.25;
const TRACE_MAX = 400;

export function loadPrefs(store: Pick<Storage, 'getItem'> | null): SoundPrefs {
  try {
    const p = JSON.parse(store?.getItem(KEY) ?? 'null') as Partial<SoundPrefs> | null;
    return {
      on: typeof p?.on === 'boolean' ? p.on : DEFAULT_PREFS.on,
      volume: typeof p?.volume === 'number' && p.volume >= 0 && p.volume <= 1 ? p.volume : DEFAULT_PREFS.volume,
    };
  } catch { return { ...DEFAULT_PREFS }; }
}

const savePrefs = (store: Pick<Storage, 'setItem'> | null, p: SoundPrefs) => {
  try { store?.setItem(KEY, JSON.stringify(p)); } catch { /* private mode: this visit only */ }
};

const storage = (): Storage | null => { try { return window.localStorage; } catch { return null; } };

type TracedCue = ScheduledCue & { wall: number; ctxTime: number };

export function createM477Sound({ base, fetchFn }: { base: string; fetchFn?: typeof fetch }): SoundPort {
  const AC: typeof AudioContext | undefined = typeof window === 'undefined' ? undefined : window.AudioContext;
  const listeners = new Set<() => void>();
  let prefs = loadPrefs(storage());
  let armed = false;
  let ctx: AudioContext | null = null;
  let synth: PrinterSynth | null = null;
  const model = new SoundModel();
  let cursor: number | null = null;
  let running = false;
  let pollTimer: ReturnType<typeof setTimeout> | null = null;
  let tickTimer: ReturnType<typeof setInterval> | null = null;
  const trace: TracedCue[] = [];
  let view: SoundView = { ...prefs, waiting: !armed, supported: !!AC };

  const publish = () => {
    view = { ...prefs, waiting: prefs.on && !armed, supported: !!AC };
    for (const l of listeners) l();
  };

  const visible = () => typeof document === 'undefined' || document.visibilityState === 'visible';

  const poll = async () => {
    pollTimer = null;
    if (!running || !ctx) return;
    try {
      const ans = await fetchActivity(base, cursor, fetchFn);
      if (running && ctx && ans) {
        if (ans.reset || cursor == null) {
          cursor = ans.seq;
        } else {
          const answeredAt = ctx.currentTime;
          const timed = ans.events.map((e) => ({ at: playAt(e, ans.now, answeredAt), e }));
          model.feed(timed.sort((a, b) => a.at - b.at), answeredAt);  // a /TOP is dated ahead of its burst
          cursor = ans.seq;
        }
      }
    } catch { /* the hardware plane is not answering: try again */ }
    if (running) pollTimer = setTimeout(() => void poll(), POLL_MS);
  };

  const tick = () => {
    if (!ctx || !synth) return;
    const now = ctx.currentTime;
    for (const c of model.take(now + LOOKAHEAD)) {
      synth.play(c.cue, c.at);
      trace.push({ ...c, wall: Date.now(), ctxTime: now });
      if (trace.length > TRACE_MAX) trace.shift();
    }
  };

  const stop = () => {
    if (!running) return;
    running = false;
    if (pollTimer) clearTimeout(pollTimer);
    if (tickTimer) clearInterval(tickTimer);
    pollTimer = tickTimer = null;
    synth?.silence();
    model.reset();
    cursor = null;
    void ctx?.suspend().catch(() => {});
  };

  const update = () => {
    const want = listeners.size > 0 && prefs.on && !isHushed() && armed && visible() && !!ctx;
    if (!want) return stop();
    synth?.setVolume(prefs.volume);
    if (running) return;
    running = true;
    void ctx!.resume().catch(() => {});
    tickTimer = setInterval(tick, TICK_MS);
    void poll();
  };

  // The first gesture: make (or resume) the context inside it, as browsers require.
  const onGesture = () => {
    if (!AC) return;
    if (!ctx && prefs.on) {
      ctx = new AC();
      synth = new PrinterSynth(ctx);
      synth.setVolume(prefs.volume);
    }
    if (ctx && prefs.on && !isHushed()) void ctx.resume().catch(() => {});
    if (!armed) { armed = true; publish(); }
    update();
  };
  const onVisibility = () => update();
  let unhush = () => {};

  if (typeof window !== 'undefined') {
    (window as unknown as { __khM477Sound?: unknown }).__khM477Sound = {
      trace: () => trace.slice(),
      state: () => ({ running, cursor, armed, prefs, ctx: ctx?.state ?? null }),
      render: (cues: ScheduledCue[], seconds?: number) => renderCues(cues, seconds),
    };
  }

  return {
    subscribe(onChange) {
      listeners.add(onChange);
      if (listeners.size === 1) {
        window.addEventListener('pointerdown', onGesture, { capture: true });
        window.addEventListener('keydown', onGesture, { capture: true });
        document.addEventListener('visibilitychange', onVisibility);
        unhush = onHush(update);
        update();
      }
      return () => {
        listeners.delete(onChange);
        if (listeners.size === 0) {
          window.removeEventListener('pointerdown', onGesture, { capture: true });
          window.removeEventListener('keydown', onGesture, { capture: true });
          document.removeEventListener('visibilitychange', onVisibility);
          unhush();
          update();
        }
      };
    },
    snapshot: () => view,
    setOn(on) {
      prefs = { ...prefs, on };
      savePrefs(storage(), prefs);
      if (on) onGesture();  // the toggle's own click is a gesture
      publish();
      update();
    },
    setVolume(v) {
      prefs = { ...prefs, volume: Math.max(0, Math.min(1, v)) };
      savePrefs(storage(), prefs);
      publish();
      update();
    },
  };
}
