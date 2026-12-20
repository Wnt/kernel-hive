// The M477 page in views: Front (the printer with the live screen in its drawn
// panel), Back, Service. What is offered where, that the picture is never
// remounted, that a click on the embedded screen lands on the right panel
// pixel at any size and zoom, and that the "Print a document" section is gone.
import { createElement } from 'react';
import { act, create, type ReactTestInstance, type ReactTestRenderer } from 'react-test-renderer';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { clientToGuest } from '../../grid/letterbox';
import { DeviceStage } from '../DeviceStage';
import { DEVICE_KEY_INPUT_CLASS, type Box, type DeviceFlags, type DeviceHardware } from '../deviceTypes';
import { HPM477_DRAWING, M477_VIEWS } from './drawing';
import { screenRender } from '../deviceScreenScale';
import { FRONT_SCREEN, PANEL_BOX, PANEL_CLOSE_UP, PANEL_SCALE } from './geometry';
import { createM477Hardware, m477PortFlags, type M477Hardware } from './hardware';
import type { M477State } from './logic';
import model from './m477.json';
import { PrintedPagesButton } from './PrintedPagesButton';
import { createSheetsStore } from './sheetsStore';

afterEach(() => vi.unstubAllGlobals());

const RUNNING = m477PortFlags({ phase: 'ready', power: 'on', responsive: true, scanner: { models: true } } as M477State,
  { tray: [{ serial: 1, run: 1, sheet: 1 }] }, {});
const FRONT = M477_VIEWS[0].box!;

const mount = async (hardware: DeviceHardware | null, picture = createElement('video', { 'data-testid': 'pic' })) => {
  const events = { addEventListener: vi.fn(), removeEventListener: vi.fn() };
  vi.stubGlobal('window', { ...events, confirm: () => true });
  vi.stubGlobal('document', { ...events, hidden: false, getElementById: vi.fn(() => null) });
  let view: ReactTestRenderer;
  await act(() => {
    view = create(createElement(DeviceStage, { drawing: HPM477_DRAWING, handle: null, hardware, children: picture }));
  });
  return view!;
};
const port = (flags: DeviceFlags = RUNNING, doAct = vi.fn()): DeviceHardware =>
  ({ subscribe: () => () => {}, snapshot: () => flags, act: doAct });
const tab = (v: ReactTestRenderer, id: string) => v.root.findByProps({ role: 'tab', 'data-view': id });
const parts = (v: ReactTestRenderer) =>
  v.root.findAll((n) => typeof n.props['data-part'] === 'string').map((n) => n.props['data-part'] as string);
const svgBox = (v: ReactTestRenderer): Box => {
  const [x, y, w, h] = String(v.root.findByType('svg').props.viewBox).split(' ').map(Number);
  return { x, y, w, h };
};
const screenStyle = (v: ReactTestRenderer) => v.root.findByProps({ 'data-testid': 'dev-screen' }).props.style;

describe('HP M477 views', () => {
  it('opens on the Front view: the printer, its front parts and panel keys, the picture in its panel', async () => {
    const v = await mount(port());
    try {
      expect(M477_VIEWS.map((x) => x.label)).toEqual(['Front', 'Back', 'Service']);
      expect(tab(v, 'front').props['aria-selected']).toBe(true);
      expect(svgBox(v)).toEqual(FRONT);
      const here = parts(v);
      for (const id of ['power', 'bin', 'front-door', 'tray1', 'tray2', 'lid', 'feeder', 'mini-key-back', 'mini-key-home', 'mini-key-help']) {
        expect(here, id).toContain(id);
      }
      expect(here).not.toContain('rear-door');
      expect(here).not.toContain('cord');
      expect(v.root.findByProps({ 'data-testid': 'dev-device' }).props.inert).toBe(false);
      expect(v.root.findAllByProps({ 'data-testid': 'pic' })).toHaveLength(1);
      expect(v.root.findAllByProps({ 'data-testid': 'm477-service' })).toHaveLength(0);
    } finally {
      await act(() => v.unmount());
    }
  });

  it('shows the back with its own parts, and keeps the SAME picture as a read-only thumbnail', async () => {
    const v = await mount(port());
    try {
      const pic = v.root.findByProps({ 'data-testid': 'pic' });
      await act(() => tab(v, 'back').props.onClick());
      expect(tab(v, 'back').props['aria-selected']).toBe(true);
      expect(svgBox(v)).toEqual(M477_VIEWS[1].box);
      expect(parts(v).sort()).toEqual(['cord', 'rear-door']);
      const device = v.root.findByProps({ 'data-testid': 'dev-device' });
      expect(device.props.inert).toBe(true);
      expect(screenStyle(v)).toMatchObject({ inset: 0 });
      // one outline in the document at a time (its layers carry ids)
      expect(v.root.findAllByType('svg')).toHaveLength(1);
      expect(v.root.findByProps({ 'data-testid': 'pic' })).toBe(pic);
      await act(() => device.props.onClick());
      expect(tab(v, 'front').props['aria-selected']).toBe(true);
      expect(v.root.findByProps({ 'data-testid': 'pic' })).toBe(pic);
    } finally {
      await act(() => v.unmount());
    }
  });

  it('moves between the tabs with the arrow keys, Home and End', async () => {
    const v = await mount(port());
    try {
      const list = v.root.findByProps({ role: 'tablist' });
      const key = (k: string) => act(() => list.props.onKeyDown({ key: k, preventDefault: () => {} }));
      await key('ArrowRight');
      expect(tab(v, 'back').props['aria-selected']).toBe(true);
      await key('End');
      expect(tab(v, 'service').props['aria-selected']).toBe(true);
      await key('ArrowRight');
      expect(tab(v, 'front').props['aria-selected']).toBe(true);
      await key('ArrowLeft');
      expect(tab(v, 'service').props['aria-selected']).toBe(true);
      await key('Home');
      expect(tab(v, 'front').props['aria-selected']).toBe(true);
      expect(tab(v, 'front').props.tabIndex).toBe(0);
      expect(tab(v, 'back').props.tabIndex).toBe(-1);
    } finally {
      await act(() => v.unmount());
    }
  });

  it('keeps every key of the bar and the service page away from the guest', async () => {
    const v = await mount(port());
    try {
      expect(v.root.findByProps({ 'data-testid': 'dev-view-bar' }).props['data-key-owner']).toBe('');
      await act(() => tab(v, 'service').props.onClick());
      const service = v.root.findByProps({ 'data-testid': 'm477-service' });
      let owner: ReactTestInstance | null = service;
      while (owner && owner.props['data-key-owner'] === undefined) owner = owner.parent;
      expect(owner).not.toBeNull();
      for (const b of service.findAllByType('input')) expect(String(b.props.className)).not.toContain(DEVICE_KEY_INPUT_CLASS);
    } finally {
      await act(() => v.unmount());
    }
  });

  it('has no "Print a document" section and no print control', async () => {
    const v = await mount(port());
    try {
      await act(() => tab(v, 'service').props.onClick());
      const text = JSON.stringify(v.toJSON());
      expect(text).not.toMatch(/Print a document|Hello page|Colour bars|Alignment grid/);
      expect(text).toMatch(/Jam on the next page/);
      expect(text).toMatch(/Toner/);
      expect(text).toMatch(/Phone line/);
    } finally {
      await act(() => v.unmount());
    }
    const fetchFn = vi.fn(async () => ({ ok: true, json: async () => ({}) }) as Response) as unknown as typeof fetch;
    createM477Hardware({ base: '/mfp/hpm477', fetchFn }).act({ call: 'print', body: { doc: 'hello' } });
    await Promise.resolve();
    expect(fetchFn).not.toHaveBeenCalled();
  });
});

describe('HP M477 touch screen on the front view', () => {
  it('lies on the drawn screen of the front panel, grown 2x, at exactly the 480 x 272 aspect', () => {
    const [a, , , d, e, f] = model.screenMini.matrix;
    const front = model.layouts.wide.place.front;
    // the panel grows about a point of the front view: the screen is the
    // export's small screen, scaled PANEL_SCALE about that same point
    expect(PANEL_SCALE).toBe(2);
    expect(a).toBe(d);
    expect(FRONT_SCREEN.w / FRONT_SCREEN.h).toBeCloseTo(480 / 272, 9);
    expect(FRONT_SCREEN.w).toBeCloseTo(PANEL_SCALE * a * 480, 6);
    expect(FRONT_SCREEN.h).toBeCloseTo(PANEL_SCALE * d * 272, 6);
    const anchorX = (front.x + e - FRONT_SCREEN.x / PANEL_SCALE) / (1 - 1 / PANEL_SCALE);
    const anchorY = (front.y + f - FRONT_SCREEN.y / PANEL_SCALE) / (1 - 1 / PANEL_SCALE);
    // the same anchor grows the whole assembly
    expect(PANEL_BOX.x + PANEL_BOX.w).toBeCloseTo(anchorX + PANEL_SCALE * (front.x + 273 - anchorX), 6);
    expect(PANEL_BOX.y).toBeCloseTo(anchorY + PANEL_SCALE * (front.y + 139 - anchorY), 1);
    expect(HPM477_DRAWING.screen).toBe(FRONT_SCREEN);
    for (const box of [FRONT, PANEL_CLOSE_UP, PANEL_BOX]) {
      expect(FRONT_SCREEN.x >= box.x && FRONT_SCREEN.x + FRONT_SCREEN.w <= box.x + box.w).toBe(true);
      expect(FRONT_SCREEN.y >= box.y && FRONT_SCREEN.y + FRONT_SCREEN.h <= box.y + box.h).toBe(true);
    }
    // the whole front of the printer is still in the Front view
    const own = { x: front.x, w: model.views.front.w };
    expect(FRONT.x <= own.x && FRONT.x + FRONT.w >= own.x + own.w).toBe(true);
  });

  it('gives no part a hit box under the grown panel but its own keys', () => {
    for (const p of HPM477_DRAWING.parts!) {
      if (p.id.startsWith('mini-key-')) continue;
      for (const st of p.states) {
        const b = st.box;
        const under = b.x < PANEL_BOX.x + PANEL_BOX.w && PANEL_BOX.x < b.x + b.w
          && b.y < PANEL_BOX.y + PANEL_BOX.h && PANEL_BOX.y < b.y + b.h;
        expect(under, `${p.id} ${st.when}`).toBe(false);
      }
    }
  });

  // The device box on the page is the view's region at some pixel size; the
  // drawn screen is placed in it by percentages; inside it, the picture's own
  // box (deviceScreenScale) is an integer multiple of the panel on whole
  // device pixels where one fits, else the whole drawn screen. StreamView maps
  // a click on the picture with clientToGuest. A pixel of the panel must come
  // back as itself — whole printer and close-up, phone to wide desktop, DPR 1 and 2.
  it.each([false, true].flatMap((zoom) => [390, 800, 1200, 1900].flatMap((width) => [1, 2].map((dpr) => [zoom, width, dpr] as const))))(
    'maps a click on the embedded screen to the panel pixel under it (close-up %s, %i px wide, DPR %i)', async (zoom, width, dpr) => {
      const v = await mount(port());
      try {
        if (zoom) await act(() => v.root.findByProps({ 'data-testid': 'dev-view-zoom' }).props.onClick());
        const region = svgBox(v);
        expect(region).toEqual(zoom ? PANEL_CLOSE_UP : FRONT);
        const height = (width * region.h) / region.w;
        const st = screenStyle(v);
        const num = (p: string) => parseFloat(p) / 100;
        const drawn = {
          left: 50.3 + num(st.left) * width, top: 80.7 + num(st.top) * height,
          width: num(st.width) * width, height: num(st.height) * height,
        };
        // the rect is where the drawn screen is
        expect(drawn.left).toBeCloseTo(50.3 + ((FRONT_SCREEN.x - region.x) / region.w) * width, 6);
        const r = screenRender(drawn, dpr, { w: 480, h: 272 });
        const pic = { left: drawn.left + r.x, top: drawn.top + r.y, width: r.w, height: r.h };
        expect(pic.width / pic.height).toBeCloseTo(480 / 272, 6);
        expect(pic.width).toBeLessThanOrEqual(drawn.width * 1.02 + 1e-9);
        expect(pic.width).toBeGreaterThanOrEqual(drawn.width * 0.88 - 1e-9);
        if (r.crisp) {
          const k = (pic.width * dpr) / 480;
          expect(k).toBeCloseTo(Math.round(k), 9);
          expect(pic.left * dpr).toBeCloseTo(Math.round(pic.left * dpr), 6);
          expect(pic.top * dpr).toBeCloseTo(Math.round(pic.top * dpr), 6);
        }
        for (const [px, py] of [[0, 0], [95, 125], [240, 136], [479, 271]]) {
          const cx = pic.left + (px / 479) * pic.width;
          const cy = pic.top + (py / 271) * pic.height;
          expect(clientToGuest(cx, cy, pic, { w: 480, h: 272 }, true, false)).toEqual({ x: px, y: py });
        }
      } finally {
        await act(() => v.unmount());
      }
    });

  it('puts the Back, Home and Help keys under the screen on the front panel, each sending its key, and wins over the bin', async () => {
    const doAct = vi.fn();
    const v = await mount(port(RUNNING, doAct));
    try {
      const ids = HPM477_DRAWING.parts!.map((p) => p.id);
      const bin = HPM477_DRAWING.parts!.find((p) => p.id === 'bin')!.states[0].box;
      const panelFace = PANEL_BOX;
      for (const [id, key] of [['mini-key-back', 'back'], ['mini-key-home', 'home'], ['mini-key-help', 'help']]) {
        const part = HPM477_DRAWING.parts!.find((p) => p.id === id)!;
        const { box } = part.states[0];
        expect(box.y).toBeGreaterThan(FRONT_SCREEN.y + FRONT_SCREEN.h);
        expect(box.x >= panelFace.x && box.x + box.w <= panelFace.x + panelFace.w).toBe(true);
        expect(box.x >= PANEL_CLOSE_UP.x && box.x + box.w <= PANEL_CLOSE_UP.x + PANEL_CLOSE_UP.w).toBe(true);
        // the export's `over: ["bin"]`: painted after the bin (later = on top),
        // and no hit box of the bin lies under the key
        expect(ids.indexOf(id)).toBeGreaterThan(ids.indexOf('bin'));
        const overlap = box.x < bin.x + bin.w && bin.x < box.x + box.w && box.y < bin.y + bin.h && bin.y < box.y + box.h;
        expect(overlap, `${id} vs bin`).toBe(false);
        const input = v.root.findByProps({ 'data-part': id }).findByType('input');
        expect(input.props['aria-label']).toMatch(/key$/);
        await act(() => input.props.onClick());
        expect(doAct).toHaveBeenLastCalledWith({ call: 'key', body: { key } });
      }
      expect(doAct).not.toHaveBeenCalledWith(expect.objectContaining({ call: 'take' }));
      expect(ids).not.toContain('key-back');
      expect(v.root.findAllByProps({ 'data-testid': 'm477-front-keys' })).toHaveLength(1);
    } finally {
      await act(() => v.unmount());
    }
  });
});

describe('HP M477 printed pages button', () => {
  const withSheets = (records: { serial: number; image: string; run: number; sheet: number; taken?: string }[]) => {
    const sheets = createSheetsStore('/mfp/hpm477');
    sheets.setRecords(records);
    return { ...port(), sheets } as unknown as M477Hardware;
  };

  it('counts the printed sheets and opens the viewer on all of them', async () => {
    const hw = withSheets([
      { serial: 1, image: 'p1.png', run: 1, sheet: 1, taken: 'x' },
      { serial: 2, image: 'p2.png', run: 1, sheet: 2 },
    ]);
    // In the stage's bar (the viewer it opens renders into document.body).
    const staged = await mount(hw);
    expect(staged.root.findAllByProps({ 'data-testid': 'm477-printed-pages' })).toHaveLength(1);
    await act(() => staged.unmount());
    let v: ReactTestRenderer;
    await act(() => { v = create(createElement(PrintedPagesButton, { hardware: hw })); });
    try {
      const btn = v!.root.findByProps({ 'data-testid': 'm477-printed-pages' });
      expect(btn.props.disabled).toBe(false);
      expect(JSON.stringify(btn.props.children)).toContain('2');
      await act(() => btn.props.onClick());
      const open = hw.sheets.snapshot().viewer;
      expect(open?.reason).toBe('list');
      expect(open?.sheets.map((s) => s.key)).toEqual(['1:2', '1:1']);
    } finally {
      await act(() => v!.unmount());
    }
  });

  it('is disabled while nothing has been printed', async () => {
    const v = await mount(withSheets([]));
    try {
      expect(v.root.findByProps({ 'data-testid': 'm477-printed-pages' }).props.disabled).toBe(true);
    } finally {
      await act(() => v.unmount());
    }
  });
});
