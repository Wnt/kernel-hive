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
import { M477_DOCUMENTS } from './documents';
import model from './m477.json';
import { groupSheets, type PageRecord } from './sheets';
import { createSheetsStore, type SheetsPort } from './sheetsStore';
import { m477ServiceFlags, SERVICE_API, type M477Service } from './service';
import { createScannerStore, type ScannerPort } from './scannerStore';

type Api = Record<string, { method: string; path: string; needs?: string }>;
const API: Api = { ...(model.api as Api), ...SERVICE_API };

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
    ...f, ...m477ServiceFlags(state as (M477State & M477Service) | null), svcPrintFailed: !!ui.printFailed,
    panelResponsive: responsive, panelStarting: powered && !responsive,
  };
}

/** The port, plus the printed sheets (the viewer and the "Printed pages" list)
 *  and the scanner (its dialogs and the panel's Scanner section). */
export type M477Hardware = DeviceHardware & { sheets: SheetsPort; scanner: ScannerPort };

export function createM477Hardware({ base, fetchFn, pollMs = 1300 }: PortOptions): M477Hardware {
  const sheets = createSheetsStore(base);
  const listeners = new Set<() => void>();
  const ui: M477Ui = { lid: false };
  let state: M477State | null = null;
  let pages: M477Pages | null = null;
  let flags = m477PortFlags(null, null, ui);
  let key = JSON.stringify(flags);
  let timer: ReturnType<typeof setInterval> | null = null;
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
  const refresh = async () => {
    try {
      const [s, p] = await Promise.all([call(API.state.path), call(API.pages.path)]);
      if (!s.ok || !p.ok) return;
      state = (await s.json()) as M477State;
      pages = (await p.json()) as M477Pages;
      sheets.setRecords(pages.tray as PageRecord[] | undefined);
      const svc = state as M477State & M477Service;
      scanner.setUnit(svc.scanner, svc.scan);
      publish();
    } catch { /* the unit is unreachable: keep the last picture */ }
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
    subscribe(onChange) {
      listeners.add(onChange);
      if (timer == null) {
        void refresh();
        timer = setInterval(() => void refresh(), pollMs);
      }
      return () => {
        listeners.delete(onChange);
        if (listeners.size === 0 && timer != null) {
          clearInterval(timer);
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
      if (action.call === 'print') {      // a canned document: its bytes, not JSON
        const doc = M477_DOCUMENTS.find((d) => d.id === action.body?.doc);
        if (!doc) return;
        ui.printFailed = false;
        const failed = () => { ui.printFailed = true; publish(); };
        void call(api.path, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: doc.ps })
          .then((r) => { if (!r.ok) failed(); else publish(); return refresh(); }, failed);
        return;
      }
      if (action.call === 'take') { void take(api.path); return; }
      void call(api.path, {
        method: api.method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(action.body ?? {}),
      }).then(refresh, () => {});
    },
  };
}
