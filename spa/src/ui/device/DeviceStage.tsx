// ============================================================================
//  DeviceStage — a station page presented as a drawing of the device
//  ---------------------------------------------------------------------------
//  Fills the exhibit stage with the drawing (as wide as the stage allows at
//  the drawing's aspect, in both orientations), puts the live picture —
//  `children`: StreamView's <video>/<canvas> and its connect overlays — in
//  the drawn display, and makes every drawn key a control through
//  deviceSender. The physical keyboard keeps working through StreamView's own
//  global forwarder; this component only LIGHTS the drawn key a physical key
//  corresponds to, so a visitor learns the mapping by typing.
//
//  A drawing may also have hardware PARTS (deviceTypes.ts): controls with an
//  action instead of a keysym, whose presence and effect follow the flags of
//  the station's hardware port (`hardware`). The same flags go to the outline,
//  which shows its state-driven layers by them.
// ============================================================================

import {
  useEffect, useMemo, useRef, useState, useSyncExternalStore,
  type CSSProperties, type PointerEvent as ReactPointerEvent, type ReactNode,
} from 'react';
import { createDeviceSender, type DeviceSenderHandle } from './deviceSender';
import type { DeviceDrawing, DeviceHardware } from './deviceTypes';
import { clientToPanel, touchAction, type PanelPoint } from './deviceTouch';
import { screenReady, useDeviceFlags } from './deviceScreenGate';
import { KeyCap } from './KeyCap';
import { PartControl } from './PartControl';
import './deviceStage.css';

const THEME: CSSProperties & Record<`--${string}`, string> = {
  '--dev-ink': '#151515',
  '--dev-muted': '#151515',
  // Monochrome ink, like the reference line drawing.
  '--dev-chr': '#151515',
  '--dev-body': 'var(--paper)',
  '--dev-key': 'var(--paper)',
  '--dev-down': '#cfd6df',
  '--dev-latched': 'rgba(44, 98, 166, 0.18)',
  // Tones of a drawing with more than outline and keys (hpm477): shaded and
  // black plastic, paper, a dark screen, a lit lamp, marks on black parts.
  '--dev-shade': '#77777a',
  '--dev-deep': '#2a2a2c',
  '--dev-paper': '#ffffff',
  '--dev-paper-ink': '#8a8a8a',
  '--dev-screen': '#15171a',
  '--dev-lit': '#1f9d55',
  '--dev-on-deep': '#f1efe8',
};


const codeLabel = (code: string): string =>
  code.replace(/^Key|^Digit/, '').replace(/^Arrow/, '').replace('ContextMenu', 'Menu');

export function DeviceStage({
  drawing, handle, hardware, children,
}: {
  drawing: DeviceDrawing;
  handle: DeviceSenderHandle | null;
  /** The station's hardware port, for a drawing with parts and layers. */
  hardware?: DeviceHardware | null;
  children: ReactNode;
}) {
  const handleRef = useRef(handle);
  handleRef.current = handle;
  const sender = useMemo(() => createDeviceSender(drawing, () => handleRef.current), [drawing]);
  const snap = useSyncExternalStore(sender.subscribe, sender.snapshot);
  const flags = useDeviceFlags(hardware);
  const waits = !screenReady(drawing, !!hardware, flags);
  const pointers = useRef(new Map<number, string>());
  const [echo, setEcho] = useState<ReadonlySet<string>>(new Set());

  // Nothing may stay down in the guest when the page goes away or loses focus.
  useEffect(() => {
    const flush = () => { pointers.current.clear(); sender.releaseAll(); };
    const onHide = () => { if (document.hidden) flush(); };
    window.addEventListener('blur', flush);
    document.addEventListener('visibilitychange', onHide);
    return () => {
      window.removeEventListener('blur', flush);
      document.removeEventListener('visibilitychange', onHide);
      flush();
    };
  }, [sender]);

  // Physical keyboard → light the drawn key (display only; never sends).
  useEffect(() => {
    const byCode = new Map<string, string>();
    for (const k of drawing.keys) for (const c of k.codes ?? []) byCode.set(c, k.id);
    const set = (e: KeyboardEvent, on: boolean) => {
      const id = byCode.get(e.code);
      if (!id) return;
      setEcho((prev) => {
        if (prev.has(id) === on) return prev;
        const next = new Set(prev);
        if (on) next.add(id); else next.delete(id);
        return next;
      });
    };
    const down = (e: KeyboardEvent) => set(e, true);
    const up = (e: KeyboardEvent) => set(e, false);
    const clear = () => setEcho(new Set());
    window.addEventListener('keydown', down);
    window.addEventListener('keyup', up);
    window.addEventListener('blur', clear);
    return () => {
      window.removeEventListener('keydown', down);
      window.removeEventListener('keyup', up);
      window.removeEventListener('blur', clear);
    };
  }, [drawing]);

  // Interim touch path (drawing.touch === 'hardware'): one gesture on the drawn
  // screen is one `touch` call, in panel pixels.
  const touchDown = useRef(new Map<number, PanelPoint>());
  const panelPx = drawing.screenPixels;
  const touchOn = drawing.touch === 'hardware' && !!hardware && !!panelPx;
  const panelPoint = (e: ReactPointerEvent<HTMLDivElement>) =>
    panelPx ? clientToPanel(e.currentTarget.getBoundingClientRect(), e.clientX, e.clientY, panelPx) : null;
  const onTouchDown = (e: ReactPointerEvent<HTMLDivElement>) => {
    if (e.button !== 0 && e.pointerType === 'mouse') return;
    const p = panelPoint(e);
    if (!p) return;
    e.preventDefault();
    try { e.currentTarget.setPointerCapture(e.pointerId); } catch { /* not capturable */ }
    touchDown.current.set(e.pointerId, p);
  };
  const onTouchUp = (e: ReactPointerEvent<HTMLDivElement>) => {
    const from = touchDown.current.get(e.pointerId);
    if (!from) return;
    touchDown.current.delete(e.pointerId);
    const to = panelPoint(e) ?? from;
    hardware?.act(touchAction(from, to));
  };

  const onDown = (id: string) => (e: ReactPointerEvent<SVGGElement>) => {
    if (e.button !== 0 && e.pointerType === 'mouse') return;
    e.preventDefault();
    try { e.currentTarget.setPointerCapture(e.pointerId); } catch { /* not capturable */ }
    pointers.current.set(e.pointerId, id);
    sender.press(id);
  };
  const onUp = (e: ReactPointerEvent<SVGGElement>) => {
    const id = pointers.current.get(e.pointerId);
    if (id == null) return;
    pointers.current.delete(e.pointerId);
    sender.release(id);
  };

  const { w: W, h: H } = drawing.viewBox;
  const sc = drawing.screen;
  const pct = (v: number, of: number) => `${(v / of) * 100}%`;

  // A drawing with a service panel shares the row with it (wrapping below on a
  // narrow stage); the drawing then takes the width the panel leaves.
  const Service = hardware ? drawing.Service : undefined;
  const deviceStyle: CSSProperties = Service
    ? { ...S.device, flex: '1 1 560px', maxWidth: 1500, aspectRatio: `${W} / ${H}` }
    : { ...S.device, width: 'min(calc(100cqw - 8px), 1500px)', aspectRatio: `${W} / ${H}` };

  const device = (
      <div role="group" aria-label={drawing.name} style={deviceStyle}>
        <svg viewBox={`0 0 ${W} ${H}`} style={S.svg} fontFamily="Arial, Helvetica, sans-serif">
          <drawing.Outline flags={flags} />
          {drawing.keys.map((k) => {
            const role = drawing.mods[k.id];
            return (
              <KeyCap
                key={k.id}
                k={k}
                down={snap.pressed.has(k.id) || echo.has(k.id)}
                latched={!!role && snap.latched.has(role)}
                shortcut={(k.codes ?? []).map(codeLabel).join(' / ')}
                onDown={onDown(k.id)}
                onUp={onUp}
                onPress={() => sender.press(k.id)}
                onRelease={() => sender.release(k.id)}
              />
            );
          })}
          {(drawing.parts ?? []).map((part) => {
            const state = part.states.find((st) => flags[st.when]);
            if (!state || !hardware) return null;
            return (
              <PartControl
                key={part.id}
                id={part.id}
                state={state}
                attention={!!part.attention && !!flags[part.attention]}
                onAct={() => {
                  if (state.action.confirm && !window.confirm(state.action.confirm)) return;
                  hardware.act(state.action);
                }}
              />
            );
          })}
        </svg>
        <div
          className="dev-screen"
          style={{ ...S.screen, left: pct(sc.x, W), top: pct(sc.y, H), width: pct(sc.w, W), height: pct(sc.h, H) }}
        >
          {children}
          {touchOn && (
            <div
              className="dev-touch"
              data-testid="dev-touch"
              style={S.touch}
              onPointerDown={onTouchDown}
              onPointerUp={onTouchUp}
              onPointerCancel={(e) => touchDown.current.delete(e.pointerId)}
              onContextMenu={(e) => e.preventDefault()}
            />
          )}
          {waits && (
            <div className="dev-screen-wait" data-testid="dev-screen-wait" style={S.wait} role="status"
              onContextMenu={(e) => e.preventDefault()}>
              {drawing.screenReady && flags[drawing.screenReady.starting] ? drawing.screenReady.label : null}
            </div>
          )}
        </div>
      </div>
  );

  return (
    <div className="dev-stage" style={{ ...THEME, ...S.fill }}>
      {Service ? (
        <div className="dev-stage-row">
          {device}
          <Service flags={flags} act={(a) => hardware?.act(a)} hardware={hardware ?? undefined} />
        </div>
      ) : device}
      {hardware && drawing.Overlay && <drawing.Overlay hardware={hardware ?? undefined} />}
    </div>
  );
}

const S: Record<string, CSSProperties> = {
  fill: {
    position: 'absolute', inset: 0, containerType: 'size', display: 'flex', flexDirection: 'column',
    alignItems: 'center', justifyContent: 'safe center', overflow: 'auto', paddingBlock: 4,
  },
  device: { position: 'relative', flex: '0 0 auto' },
  svg: { position: 'absolute', inset: 0, width: '100%', height: '100%', display: 'block', overflow: 'visible' },
  // The picture sits exactly on the drawn panel; overlays inside it (connect
  // spinner, power-on) are absolutely placed and stay within the panel.
  touch: { position: 'absolute', inset: 0, zIndex: 5, touchAction: 'none', cursor: 'pointer' },
  screen: { position: 'absolute', overflow: 'hidden', background: '#15171a' },
  // Over the picture (and its connect overlays) while the device is not usable:
  // it takes the pointer, and says why.
  wait: {
    position: 'absolute', inset: 0, zIndex: 6, touchAction: 'none', cursor: 'progress', background: 'rgba(0, 0, 0, 0.2)',
    display: 'flex', alignItems: 'flex-end', justifyContent: 'center', paddingBottom: '6%',
    color: '#f1efe8', font: '600 clamp(10px, 2.2cqw, 18px) Arial, Helvetica, sans-serif',
    textShadow: '0 1px 2px #000',
  },
};
