// ============================================================================
//  hpm477/hardware — the M477 station's hardware port
//  ---------------------------------------------------------------------------
//  DeviceHardware (deviceTypes.ts) over the emulator front end's HTTP API:
//  the flags come from GET state + GET pages (polled while someone listens),
//  an action is one POST of the model's call table (m477.json "api"). The one
//  thing the front end does not hold is kept here: the scanner lid (it has no
//  sensor; lifting it is a look at the glass).
//
//  The scanner (E4, scannerStore.ts): lifting the lid, or putting a document
//  into the feeder, opens the library to choose the document from, when the
//  unit's scanner takes documents while it runs; the drawing's own feeder call
//  ({"sheets": 1}: blank default sheets) is what a unit without that does.
//
//  `base` is where the hive serves the unit's front end to the browser. This
//  module does not decide that — see the proposal's README.
// ============================================================================

import type { DeviceAction, DeviceFlags, DeviceHardware } from '../deviceTypes';
import { m477Offer } from './drawing';
import { m477Flags, type M477Pages, type M477State, type M477Ui } from './logic';
import model from './m477.json';
import { groupSheets, sheetsOut, type PageLists, type PageRecord } from './sheets';
import { createSheetsStore, type SheetsPort } from './sheetsStore';
import { m477ServiceFlags, SERVICE_API, type M477Service } from './service';
import { createScannerStore, type ScannerPort } from './scannerStore';
import { createM477Sound, type SoundPort } from './sound/soundStore';

type Api = Record<string, { method: string; path: string; needs?: string }>;
const API: Api = { ...(model.api as Api), ...SERVICE_API };

/** How long one read of the unit may take before it is given up (and retried). */
const READ_TIMEOUT_MS = 10_000;
let generation = 0;

interface PortOptions {
  base: string;
  fetchFn?: typeof fetch;
  pollMs?: number;
}

/** The model's flags, plus `flag&needs` for every part state whose call acts
 *  only on a running unit (drawing.ts m477Offer). */
export function m477PortFlags(state: M477State | null, pages: M477Pages | null, ui: M477Ui): DeviceFlags {
  const f: Record<string, boolean> = { ...m477Flags(state, pages, ui) };
  for (const c of model.controls) {
    for (const s of c.states) {
      const name = m477Offer(s.when, s.call);
      if (name !== s.when) f[name] = !!f[s.when] && !!f[API[s.call].needs ?? 'always'];
    }
  }
  // The panel takes touch only once the unit keeps up (drawing.ts screenReady);
  // until then a unit that is on or powering on is "starting".
  const responsive = !!state?.responsive;
  const powered = state?.power === 'on' || state?.power === 'starting';
  return {
    ...f, ...m477ServiceFlags(state as (M477State & M477Service) | null),
    panelResponsive: responsive, panelStarting: powered && !responsive,
  };
}

/** The port, plus the printed sheets (the viewer and the "Printed pages" list),
 *  the scanner (its dialogs and the panel's Scanner section) and the printer's
 *  sounds (sound/: its own feed, polled only while the sound plays). */
export type M477Hardware = DeviceHardware & { sheets: SheetsPort; scanner: ScannerPort; sound: SoundPort };

export function createM477Hardware({ base, fetchFn, pollMs = 1300 }: PortOptions): M477Hardware {
  const sheets = createSheetsStore(base);
  const listeners = new Set<() => void>();
  const ui: M477Ui = { lid: false };
  let state: M477State | null = null;
  let pages: M477Pages | null = null;
  let flags = m477PortFlags(null, null, ui);
  let key = JSON.stringify(flags);
  let timer: ReturnType<typeof setTimeout> | null = null;
  let polling = 0;                       // the running poll loop's generation (0: none)
  let inFlight: Promise<void> | null = null;
  let again = false;
  const call = (path: string, init?: RequestInit) => (fetchFn ?? fetch)(base + path, init);
  const scanner = createScannerStore({ base, call, refresh: () => void refresh() });

  const publish = () => {
    const next = m477PortFlags(state, pages, ui);
    const k = JSON.stringify(next);
    if (k === key) return;
    flags = next;
    key = k;
    for (const l of listeners) l();
  };
  // One read of the unit at a time, each bounded. The front end's state can
  // take seconds to answer; a fixed-rate poll that does not wait for the last
  // answer piles requests up behind it (every open tab adds its own), until a
  // fresh page's first answer takes longer than anyone waits — the page then
  // never learns the unit is on (no panel keys, the screen covered).
  const readOnce = async () => {
    const abort = typeof AbortController === 'undefined' ? null : new AbortController();
    const limit = abort && setTimeout(() => abort.abort(), READ_TIMEOUT_MS);
    const init = abort ? { signal: abort.signal } : undefined;
    try {
      const [s, p] = await Promise.all([call(API.state.path, init), call(API.pages.path, init)]);
      if (!s.ok || !p.ok) return;
      state = (await s.json()) as M477State;
      pages = (await p.json()) as M477Pages;
      sheets.setRecords(sheetsOut(pages as PageLists, !!(state.engine as { jammed?: boolean } | undefined)?.jammed));
      const svc = state as M477State & M477Service;
      scanner.setUnit(svc.scanner, svc.scan);
      publish();
    } catch { /* the unit is unreachable or slow: keep the last picture */ } finally {
      if (limit) clearTimeout(limit);
    }
  };
  // A refresh asked for while one runs is one more read right after it.
  const refresh = (): Promise<void> => {
    if (inFlight) { again = true; return inFlight; }
    inFlight = (async () => {
      do { again = false; await readOnce(); } while (again);
    })().finally(() => { inFlight = null; });
    return inFlight;
  };
  // The poll: the next read `pollMs` after the last answer, never before it.
  const poll = async (gen: number) => {
    timer = null;
    await refresh();
    if (polling === gen) timer = setTimeout(() => void poll(gen), pollMs);
  };

  // The visitor takes the sheets out of the bin: the front end answers with the
  // records it took, and they are shown at once (newest first).
  const take = (path: string) =>
    call(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' })
      .then(async (r) => {
        if (!r.ok) return;
        const got = ((await r.json()) as { taken?: PageRecord[] }).taken;
        sheets.open(groupSheets(got, base), 0, 'taken');
      })
      .catch(() => {})
      .then(refresh);

  return {
    sheets,
    scanner,
    sound: createM477Sound({ base, fetchFn }),
    subscribe(onChange) {
      listeners.add(onChange);
      if (!polling) {
        polling = ++generation;
        void poll(polling);
      }
      return () => {
        listeners.delete(onChange);
        if (listeners.size === 0 && polling) {
          polling = 0;
          if (timer != null) clearTimeout(timer);
          timer = null;
        }
      };
    },
    snapshot: () => flags,
    act(action: DeviceAction) {
      const takesDocs = scanner.snapshot().ready;
      if (action.call === 'ui') {         // the page's own state: the lid
        Object.assign(ui, action.body);
        publish();
        // Lifting the lid is where a document goes onto the glass.
        if (action.body?.lid === true && takesDocs) scanner.open({ kind: 'glass' });
        return;
      }
      if (action.call === 'feeder' && Number(action.body?.sheets) > 0 && takesDocs) {
        scanner.open({ kind: 'feeder' });  // which documents, from the library
        return;
      }
      const api = API[action.call];
      if (!api) return;
      if (action.call === 'take') { void take(api.path); return; }
      void call(api.path, {
        method: api.method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(action.body ?? {}),
      }).then(refresh, () => {});
    },
  };
}
