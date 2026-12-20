// ============================================================================
//  hpm477/logic — what the M477 drawing shows for a hardware state
//  ---------------------------------------------------------------------------
//  A TypeScript port of flags() in the emulator project's m477-logic.js (the
//  drawing's own page uses that file). Inputs are the emulator front end's
//  JSON as it is: GET /api/state, GET /api/pages, and the page's own state
//  (the scanner lid, which has no sensor). The result names every flag the
//  model (m477.json) uses for a layer or a part state.
//
//  The two implementations are held together by flags.vectors.json: 160
//  states with the flags the original computes, exported with the drawing and
//  checked here by hpm477.test.ts.
// ============================================================================

import type { DeviceFlags } from '../deviceTypes';

interface Doors { front?: boolean | null; rear?: boolean | null }

/** GET /api/state of the emulator front end — the fields the drawing reads. */
export interface M477State {
  phase?: string;
  power?: string;
  /** Ready AND the guest keeps up with the wall clock (true ~60-75 s after Ready). */
  responsive?: boolean;
  hw?: {
    doors?: Doors;
    tray2_out?: boolean;
    paper?: Record<string, number>;
    cord?: boolean;
    feeder?: number;
  };
  engine?: {
    doors?: Doors;
    tray2_out?: boolean | null;
    stuck?: { access?: string | null }[];
  };
  scanner?: {
    models?: boolean | null;
    feeder?: { sheets?: number; loaded?: boolean };
    glass?: { original?: string | null };
  };
}

/** GET /api/pages — the delivered pages; `taken` once a visitor took the sheet. */
export interface M477Pages {
  tray?: { serial: number; run?: number; sheet?: number | null; taken?: unknown }[];
}

export interface M477Ui { lid?: boolean; printFailed?: boolean }

const LIVE = ['booting', 'bound', 'ready'];

/** Sheets lying in the output bin: delivered pages nobody has taken yet. Both
 *  sides of a duplex sheet are one sheet. */
export function binSheets(pages: M477Pages | null | undefined): number {
  const seen = new Set<string>();
  for (const r of pages?.tray ?? []) {
    if (r.taken) continue;
    seen.add(r.sheet != null ? `${r.run}:${r.sheet}` : `p${r.serial}`);
  }
  return seen.size;
}

export function m477Flags(
  state: M477State | null | undefined, pages: M477Pages | null | undefined, ui: M477Ui | null | undefined,
): DeviceFlags {
  const hw = state?.hw ?? {};
  const eng = state?.engine ?? {};
  const run = LIVE.includes(state?.phase ?? '');
  // The engine model's report of this run where there is one (it opens a door
  // itself in one kind of jam), else what was last set (kept while off).
  const pick = (e: boolean | null | undefined, h: boolean | undefined) => (run && e != null ? !!e : !!h);
  const doorOpen = pick(eng.doors?.front, hw.doors?.front ?? undefined);
  const rearOpen = pick(eng.doors?.rear, hw.doors?.rear ?? undefined);
  const tray2Out = pick(eng.tray2_out, hw.tray2_out);
  const p1 = (hw.paper?.['1'] ?? 0) > 0;
  const p2 = (hw.paper?.['2'] ?? 0) > 0;
  let jf = false, jr = false, jt = false, nf = false, nr = false, nt = false;
  for (const s of run ? eng.stuck ?? [] : []) {
    // Where the sheet can be reached: a door or tray the engine names, or any open one.
    if (s.access === 'front') { if (doorOpen) jf = true; else nf = true; }
    else if (s.access === 'tray2') { if (tray2Out) jt = true; else nt = true; }
    else if (s.access === 'rear') { if (rearOpen) jr = true; else nr = true; }
    else if (rearOpen) jr = true;
    else if (doorOpen) jf = true;
    else if (tray2Out) jt = true;
    else nr = true;
  }
  const n = binSheets(pages);
  const lid = !!ui?.lid;
  const sc = state?.scanner ?? {};
  // The document in the feeder: as the scanner model has it; a unit running
  // without the scanner models has no feeder; while off, what was last put in.
  let feederHas = (hw.feeder ?? 0) > 0;
  if (run && sc.models === true) feederHas = !!(sc.feeder?.loaded || (sc.feeder?.sheets ?? 0) > 0);
  else if (run && sc.models === false) feederHas = false;
  const glass = !!sc.glass?.original;
  const power = state?.power || 'off';
  const lamp = power === 'on' || power === 'starting';
  const cord = !!hw.cord;
  // The open front door and the folded-down tray 1 lie over tray 2.
  const panelUp = !doorOpen && !p1;
  return {
    always: true,
    lcdOn: run, running: run, scannerOn: run && sc.models === true,
    powerOn: power === 'on', powerOff: power === 'off' || power === 'failed',
    lampOn: lamp, lampOff: !lamp, powerBusy: power === 'starting' || power === 'stopping',
    doorClosed: !doorOpen && !p1, doorTray1: !doorOpen && p1, doorOpen,
    tray2In: !tray2Out, tray2Reach: !tray2Out && panelUp, tray2Out, tray2OutReach: tray2Out && panelUp,
    tray2Paper: tray2Out && p2, tray2Empty: tray2Out && !p2,
    paper2Take: tray2Out && panelUp && p2 && !jt, paper2Put: tray2Out && panelUp && !p2 && !jt,
    bin1: n === 1, bin2: n === 2, bin3: n === 3, bin4: n >= 4, binAny: n > 0,
    jamFront: jf, jamTray2: jt, jamTray2Reach: jt && panelUp, jamRear: jr,
    needFront: nf, needRear: nr, needTray2: nt,
    rearClosed: !rearOpen, rearOpen,
    cordIn: cord, cordOut: !cord,
    lidClosed: !lid, lidOpen: lid, glassDoc: lid && glass,
    feederDocDown: feederHas && !lid, feederDocUp: feederHas && lid,
    feederHasDown: feederHas && !lid, feederNoneDown: !feederHas && !lid,
    feederHasUp: feederHas && lid, feederNoneUp: !feederHas && lid,
  };
}
