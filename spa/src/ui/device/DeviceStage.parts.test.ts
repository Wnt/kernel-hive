import { createElement } from 'react';
import { act, create, type ReactTestRenderer } from 'react-test-renderer';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { DeviceStage } from './DeviceStage';
import type { DeviceAction, DeviceDrawing, DeviceFlags, DeviceHardware, DevicePart } from './deviceTypes';

afterEach(() => vi.unstubAllGlobals());

const OPEN: DeviceAction = { call: 'door', body: { open: true } };
const SHUT: DeviceAction = { call: 'door', body: { open: false }, confirm: 'Close it?' };
const DOOR: DevicePart = {
  id: 'door',
  attention: 'jam',
  states: [
    { when: 'closed', box: { x: 10, y: 10, w: 40, h: 60 }, label: 'Door: open it', action: OPEN },
    { when: 'open', box: { x: 10, y: 10, w: 70, h: 60 }, label: 'Door: close it', action: SHUT },
  ],
};
const seen: (DeviceFlags | undefined)[] = [];
const BOX: DeviceDrawing = {
  id: 'box',
  name: 'A box with a door',
  viewBox: { w: 100, h: 100 },
  screen: { x: 60, y: 10, w: 30, h: 17 },
  keys: [],
  mods: {},
  parts: [DOOR],
  Outline: ({ flags }) => { seen.push(flags); return null; },
};

describe('device drawing hardware parts', () => {
  const mount = async (hardware: DeviceHardware | null, confirm = true) => {
    const events = { addEventListener: vi.fn(), removeEventListener: vi.fn() };
    vi.stubGlobal('window', { ...events, confirm: () => confirm });
    vi.stubGlobal('document', { ...events, hidden: false });
    let view: ReactTestRenderer;
    await act(() => {
      view = create(createElement(DeviceStage, { drawing: BOX, handle: null, hardware, children: null }));
    });
    return view!;
  };
  const port = (flags: DeviceFlags) => {
    const doAct = vi.fn();
    const hardware: DeviceHardware = { subscribe: () => () => {}, snapshot: () => flags, act: doAct };
    return { hardware, doAct };
  };

  it('offers no part without a hardware port, and gives the outline no flags that hold', async () => {
    const view = await mount(null);
    try {
      expect(view.root.findAllByType('input')).toHaveLength(0);
      expect(Object.values(seen[seen.length - 1] ?? {}).some(Boolean)).toBe(false);
    } finally {
      await act(() => view.unmount());
    }
  });

  it('makes the live state of a part a named control whose press is the action of that state', async () => {
    const { hardware, doAct } = port({ closed: true });
    const view = await mount(hardware);
    try {
      expect(seen[seen.length - 1]).toEqual({ closed: true });
      const input = view.root.findByType('input');
      expect(input.props['aria-label']).toBe('Door: open it');
      expect(view.root.findByProps({ 'data-part': 'door' }).props.className).toBe('dev-part');
      await act(() => input.props.onClick());
      expect(doAct).toHaveBeenCalledWith(OPEN);
    } finally {
      await act(() => view.unmount());
    }
  });

  it('marks a part the hardware asks for, and asks before an action that wants a confirmation', async () => {
    const { hardware, doAct } = port({ open: true, jam: true });
    const no = await mount(hardware, false);
    try {
      const part = no.root.findByProps({ 'data-part': 'door' });
      expect(part.props.className).toContain('dev-part-attn');
      expect(part.props['data-state']).toBe('open');
      await act(() => no.root.findByType('input').props.onClick());
      expect(doAct).not.toHaveBeenCalled();
    } finally {
      await act(() => no.unmount());
    }
    const yes = await mount(hardware, true);
    try {
      await act(() => yes.root.findByType('input').props.onClick());
      expect(doAct).toHaveBeenCalledWith(SHUT);
    } finally {
      await act(() => yes.unmount());
    }
  });

  it('offers nothing while no state of the part holds', async () => {
    const view = await mount(port({}).hardware);
    try {
      expect(view.root.findAllByType('input')).toHaveLength(0);
    } finally {
      await act(() => view.unmount());
    }
  });

  describe('touch: hardware', () => {
    const TOUCH: DeviceDrawing = { ...BOX, touch: 'hardware', screenPixels: { w: 480, h: 272 } };
    const mountTouch = async (drawing: DeviceDrawing, hardware: DeviceHardware | null) => {
      const events = { addEventListener: vi.fn(), removeEventListener: vi.fn() };
      vi.stubGlobal('window', { ...events, confirm: () => true });
      vi.stubGlobal('document', { ...events, hidden: false });
      let view: ReactTestRenderer;
      await act(() => { view = create(createElement(DeviceStage, { drawing, handle: null, hardware, children: null })); });
      return view!;
    };
    const ev = (id: number, x: number, y: number) => ({
      button: 0, pointerType: 'mouse', pointerId: id, clientX: x, clientY: y,
      preventDefault: () => {},
      currentTarget: { setPointerCapture: () => {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 480, height: 272 }) },
    });

    it('turns a click on the drawn screen into a touch call and a drag into a swipe', async () => {
      const { hardware, doAct } = port({});
      const view = await mountTouch(TOUCH, hardware);
      try {
        const pad = view.root.findByProps({ 'data-testid': 'dev-touch' });
        await act(() => { pad.props.onPointerDown(ev(1, 200, 100)); pad.props.onPointerUp(ev(1, 200, 100)); });
        expect(doAct).toHaveBeenLastCalledWith({ call: 'touch', body: { x: 200, y: 100 } });
        await act(() => { pad.props.onPointerDown(ev(2, 400, 130)); pad.props.onPointerUp(ev(2, 80, 120)); });
        expect(doAct).toHaveBeenLastCalledWith({ call: 'touch', body: { x: 400, y: 130, x2: 80, y2: 120 } });
      } finally {
        await act(() => view.unmount());
      }
    });

    it('covers the screen only while the port says the device is starting, and names it', async () => {
      const GATED: DeviceDrawing = { ...BOX, touch: 'stream', screenReady: { flag: 'ready', starting: 'boot', label: 'Starting…' } };
      // No answer yet, off, or asleep: not covered — a touch is what wakes a sleeping device.
      for (const [flags, covered, text] of [
        [{}, false, null], [{ boot: true }, true, 'Starting…'], [{ ready: true }, false, null],
      ] as [DeviceFlags, boolean, string | null][]) {
        const view = await mountTouch(GATED, port(flags).hardware);
        try {
          const wait = view.root.findAllByProps({ 'data-testid': 'dev-screen-wait' });
          expect(wait).toHaveLength(covered ? 1 : 0);
          if (covered) expect(wait[0].props.children).toBe(text);
        } finally {
          await act(() => view.unmount());
        }
      }
      const free = await mountTouch(GATED, null);
      try {
        expect(free.root.findAllByProps({ 'data-testid': 'dev-screen-wait' })).toHaveLength(0);
      } finally {
        await act(() => free.unmount());
      }
    });

    it('has no touch pad for the stream path, or without a port', async () => {
      for (const [d, h] of [[BOX, port({}).hardware], [{ ...TOUCH, touch: 'stream' as const }, port({}).hardware], [TOUCH, null]] as const) {
        const view = await mountTouch(d, h);
        try {
          expect(view.root.findAllByProps({ 'data-testid': 'dev-touch' })).toHaveLength(0);
        } finally {
          await act(() => view.unmount());
        }
      }
    });
  });
});
