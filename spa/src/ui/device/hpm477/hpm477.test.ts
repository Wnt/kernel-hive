import { createElement } from 'react';
import { act, create, type ReactTestRenderer } from 'react-test-renderer';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { deviceDrawingFor, deviceHardwareFor } from '../deviceRegistry';
import { DeviceStage } from '../DeviceStage';
import type { Box, DeviceFlags, DeviceHardware } from '../deviceTypes';
import { HPM477_DRAWING, m477Offer } from './drawing';
import vectors from './flags.vectors.json';
import { createM477Hardware, m477PortFlags } from './hardware';
import { binSheets, m477Flags, type M477Pages, type M477State } from './logic';
import model from './m477.json';

afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

const inside = (b: Box, w: number, h: number) => b.x >= 0 && b.y >= 0 && b.x + b.w <= w && b.y + b.h <= h;
const overlap = (a: Box, b: Box) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;

describe('HP M477 device drawing', () => {
  it('is the drawing of the hpm477 station, with a hardware port', () => {
    expect(deviceDrawingFor('hpm477')).toBe(HPM477_DRAWING);
    expect(deviceHardwareFor('hpm477')).not.toBeNull();
    expect(deviceHardwareFor('nokia9300')).toBeNull();
    expect(deviceHardwareFor('no-such-station')).toBeNull();
  });

  it('draws the screen at the 480 x 272 aspect of the panel, inside the view box', () => {
    const { screen, viewBox } = HPM477_DRAWING;
    expect(screen.w / screen.h).toBeCloseTo(480 / 272, 6);
    expect(inside(screen, viewBox.w, viewBox.h)).toBe(true);
  });

  it('keeps every part state inside the view box and names a call of the model', () => {
    const { parts = [], viewBox } = HPM477_DRAWING;
    expect(parts.map((p) => p.id)).toEqual(
      model.controls.filter((c) => c.kind !== 'screen' && c.role === 'visitor').map((c) => c.id));
    expect(parts.some((p) => p.id === 'power')).toBe(false);
    for (const p of parts) {
      for (const s of p.states) {
        expect(inside(s.box, viewBox.w, viewBox.h), `${p.id} ${s.when}`).toBe(true);
        expect(s.label.length, `${p.id} ${s.when}`).toBeGreaterThan(3);
        expect(s.action.call === 'ui' || s.action.call in model.api, `${p.id} ${s.action.call}`).toBe(true);
      }
    }
  });

  it('computes the flags of the original logic for every exported state', () => {
    expect(vectors.length).toBeGreaterThan(150);
    for (const v of vectors) {
      const f = m477Flags(v.state as M477State | null, v.pages as M477Pages | null, v.ui);
      expect(Object.keys(f).filter((k) => f[k]).sort(), JSON.stringify(v.state)).toEqual(v.on);
    }
  });

  it('names a flag of the logic for every layer, part state and attention mark', () => {
    const known = new Set(Object.keys(m477Flags(null, null, null)));
    const used = [
      ...model.layers.map((l) => l.show),
      ...model.controls.flatMap((c) => c.states.map((s) => s.when)),
      ...Object.values(model.attention),
      ...Object.values(model.api as Record<string, { needs?: string }>).flatMap((a) => (a.needs ? [a.needs] : [])),
    ];
    expect(used.filter((f) => !known.has(f))).toEqual([]);
  });

  it('never offers two parts on the same spot, in any exported state', () => {
    const { parts = [] } = HPM477_DRAWING;
    // The one declared exception: a part that lies ON another (the stuck sheet
    // in the open front door) — it must then be painted after it.
    const over = new Map(model.controls.map((c) => [c.id, (c as { over?: string[] }).over ?? []]));
    const order = parts.map((p) => p.id);
    for (const v of vectors) {
      const f = m477PortFlags(v.state as M477State | null, v.pages as M477Pages | null, v.ui ?? {});
      const live = parts.flatMap((p) => {
        const s = p.states.find((st) => f[st.when]);
        return s ? [{ id: p.id, box: s.box }] : [];
      });
      for (let i = 0; i < live.length; i++) {
        for (let k = i + 1; k < live.length; k++) {
          if (over.get(live[k].id)?.includes(live[i].id)) {
            expect(order.indexOf(live[k].id)).toBeGreaterThan(order.indexOf(live[i].id));
            continue;
          }
          expect(overlap(live[i].box, live[k].box), `${live[i].id} / ${live[k].id}`).toBe(false);
        }
      }
    }
  });

  it('counts both sides of a duplex sheet as one sheet in the bin, and skips taken ones', () => {
    expect(binSheets({ tray: [
      { serial: 1, run: 1, sheet: 1 }, { serial: 2, run: 1, sheet: 1 },
      { serial: 3, run: 1, sheet: null }, { serial: 4, run: 1, sheet: 2, taken: '2026-01-01' },
    ] })).toBe(2);
    expect(binSheets(null)).toBe(0);
  });

  it('offers a call that needs a running unit only while it runs', () => {
    const off = m477PortFlags({ phase: 'off', power: 'off' }, null, {});
    const on = m477PortFlags({ phase: 'ready', power: 'on' }, null, {});
    expect(m477Offer('doorClosed', 'door')).toBe('doorClosed&running');
    expect(off.doorClosed).toBe(true);
    expect(off['doorClosed&running']).toBe(false);
    expect(on['doorClosed&running']).toBe(true);
    expect(m477Offer('lidClosed', 'ui')).toBe('lidClosed');
  });
});

describe('HP M477 hardware port', () => {
  const answer = (body: unknown) => ({ ok: true, json: async () => body }) as Response;

  it('polls state and pages while someone listens, and posts a part action as the model says', async () => {
    vi.useFakeTimers();
    let state: M477State = { phase: 'ready', power: 'on', hw: { doors: { front: false } } };
    const calls: { url: string; init?: RequestInit }[] = [];
    const fetchFn = vi.fn(async (url: RequestInfo | URL, init?: RequestInit) => {
      calls.push({ url: String(url), init });
      if (String(url).endsWith('/api/door')) state = { ...state, hw: { doors: { front: true } } };
      return answer(String(url).endsWith('/api/pages') ? { tray: [{ serial: 1, run: 1, sheet: 1 }] } : state);
    }) as unknown as typeof fetch;
    const port = createM477Hardware({ base: '/mfp/hpm477', fetchFn, pollMs: 1000 });
    expect(port.snapshot().doorClosed).toBe(true);
    expect(calls).toHaveLength(0);                    // nobody listens: nothing is asked

    const seen: DeviceFlags[] = [];
    const stop = port.subscribe(() => seen.push(port.snapshot()));
    await vi.advanceTimersByTimeAsync(10);
    expect(calls.map((c) => c.url)).toEqual(['/mfp/hpm477/api/state', '/mfp/hpm477/api/pages']);
    expect(port.snapshot().bin1).toBe(true);
    expect(port.snapshot()['doorClosed&running']).toBe(true);
    const before = port.snapshot();
    await vi.advanceTimersByTimeAsync(1000);
    expect(port.snapshot()).toBe(before);             // unchanged state: the same object, no notification
    expect(seen).toHaveLength(1);

    port.act({ call: 'door', body: { name: 'front', open: true } });
    await vi.advanceTimersByTimeAsync(10);
    const post = calls.find((c) => c.url === '/mfp/hpm477/api/door');
    expect(post?.init?.method).toBe('POST');
    expect(JSON.parse(String(post?.init?.body))).toEqual({ name: 'front', open: true });
    expect(port.snapshot().doorOpen).toBe(true);

    port.act({ call: 'ui', body: { lid: true } });    // the lid is the page's own state: no request
    expect(port.snapshot().lidOpen).toBe(true);
    const n = calls.length;
    stop();
    await vi.advanceTimersByTimeAsync(5000);
    expect(calls).toHaveLength(n);                    // the last listener left: polling stopped
  });
});

describe('DeviceStage with hardware parts', () => {
  const stage = async (hardware: DeviceHardware | null) => {
    const events = { addEventListener: vi.fn(), removeEventListener: vi.fn() };
    vi.stubGlobal('window', { ...events, confirm: () => true });
    vi.stubGlobal('document', { ...events, hidden: false });
    let view: ReactTestRenderer;
    await act(() => {
      view = create(createElement(DeviceStage, { drawing: HPM477_DRAWING, handle: null, hardware, children: null }));
    });
    return view!;
  };
  const port = (flags: DeviceFlags, act = vi.fn()): DeviceHardware =>
    ({ subscribe: () => () => {}, snapshot: () => flags, act });

  it('draws the printer at rest and offers nothing without a hardware port', async () => {
    const view = await stage(null);
    try {
      expect(view.root.findAllByType('input')).toHaveLength(0);
      expect(view.root.findByProps({ id: 'L-door-closed' }).props.display).toBeUndefined();
      expect(view.root.findByProps({ id: 'L-door-open' }).props.display).toBe('none');
    } finally {
      await act(() => view.unmount());
    }
  });

  it('shows the layers of the state and makes each live part a named control', async () => {
    const doAct = vi.fn();
    const flags = m477PortFlags(
      { phase: 'ready', power: 'on', hw: { doors: { front: true } }, engine: { stuck: [{ access: 'front' }] } },
      { tray: [{ serial: 1, run: 1, sheet: 1 }, { serial: 2, run: 1, sheet: 2 }] }, {});
    const view = await stage(port(flags, doAct));
    try {
      expect(view.root.findByProps({ id: 'L-door-open' }).props.display).toBeUndefined();
      expect(view.root.findByProps({ id: 'L-jam-front' }).props.display).toBeUndefined();
      expect(view.root.findByProps({ id: 'L-bin-2' }).props.display).toBeUndefined();
      expect(view.root.findByProps({ id: 'L-door-closed' }).props.display).toBe('none');
      const labels = view.root.findAllByType('input').map((i) => i.props['aria-label'] as string);
      expect(labels.some((l) => l.startsWith('Front door') && l.includes('close'))).toBe(true);
      expect(labels.some((l) => l.includes('Tray 2'))).toBe(false);   // the open door lies over it
      const jam = view.root.findByProps({ 'data-part': 'jam-front' }).findByType('input');
      await act(() => jam.props.onClick());
      expect(doAct).toHaveBeenCalledWith({ call: 'remove', body: { what: 'all' } });
    } finally {
      await act(() => view.unmount());
    }
  });
});
