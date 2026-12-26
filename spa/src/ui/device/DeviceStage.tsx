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
//
//  A drawing with VIEWS (the hpm477: Front · Back · Service) shows one at a
//  time behind DeviceViewBar: the view with the screen is the region of the
//  drawing holding the live picture, another side is its own region, and the
//  service view is the drawing's Service page. Out of its own view the picture
//  stays mounted as a small read-only thumbnail.
// ============================================================================

import {
  useEffect, useId, useMemo, useRef, useState, useSyncExternalStore,
  type CSSProperties, type PointerEvent as ReactPointerEvent, type ReactNode,
} from 'react';
import { createDeviceSender, type DeviceSenderHandle } from './deviceSender';
import { viewPanelId, viewTabId, type Box, type DeviceDrawing, type DeviceHardware } from './deviceTypes';
import { DeviceViewBar } from './DeviceViewBar';
import { clientToPanel, touchAction, type PanelPoint } from './deviceTouch';
import { screenReady, useDeviceFlags } from './deviceScreenGate';
import { useScreenRender } from './deviceScreenScale';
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
  const [viewId, setViewId] = useState(() => drawing.views?.[0]?.id ?? '');
  const [zoomed, setZoomed] = useState(false);
  const idBase = useId().replace(/:/g, '');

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
  // The picture inside the drawn screen, on whole device pixels (deviceScreenScale.ts).
  const screenRef = useRef<HTMLDivElement>(null);
  const render = useScreenRender(screenRef, panelPx ?? { w: drawing.screen.w, h: drawing.screen.h });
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

  // VIEWS (deviceTypes.ts DeviceView): one at a time behind a switcher. The
  // picture's own view is the drawing with the live screen in it; any other
  // view keeps the SAME picture element mounted, as a small read-only
  // thumbnail under it (a hidden <video> may stop being fed).
  const views = drawing.views;
  const view = views?.find((v) => v.id === viewId) ?? views?.[0];
  const pictureView = views?.find((v) => v.screen);
  const thumb = !!view && !view.screen;
  const region: Box = pictureView?.box
    ? (zoomed && pictureView.zoom ? pictureView.zoom.box : pictureView.box)
    : { x: 0, y: 0, w: W, h: H };
  const select = (id: string) => setViewId(id);

  // The keys and parts that lie in a region, over the outline.
  const layer = (shown: Box, viewOf?: string) => (
    <>
      <drawing.Outline flags={flags} />
      {drawing.keys.filter((k) => intersects(k.box, shown)).map((k) => {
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
        if (!state || !hardware || !intersects(state.box, shown)) return null;
        if (part.view && viewOf && part.view !== viewOf) return null;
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
    </>
  );
  const svgFor = (shown: Box, viewOf?: string) => (
    <svg viewBox={`${shown.x} ${shown.y} ${shown.w} ${shown.h}`} style={views ? S.svgClip : S.svg}
      fontFamily="Arial, Helvetica, sans-serif">
      {layer(shown, viewOf)}
    </svg>
  );
  // Fit a box of this aspect into the nearest size container ('contain').
  const fit = (w: number, h: number): CSSProperties => ({
    ...S.device, width: `min(100cqw, calc(100cqh * ${w / h}))`, aspectRatio: `${w} / ${h}`,
  });

  // The service page (a view without a box) needs the hardware port.
  const Service = hardware ? drawing.Service : undefined;
  const deviceStyle: CSSProperties = views
    ? (thumb ? { ...S.device, height: '100%', aspectRatio: `${sc.w} / ${sc.h}`, cursor: 'pointer' } : fit(region.w, region.h))
    // A tall device has to fit the height as well.
    : H > W ? fit(W, H) : { ...S.device, width: 'min(calc(100cqw - 8px), 1500px)', aspectRatio: `${W} / ${H}` };
  const screenStyle: CSSProperties = thumb
    ? { ...S.screen, inset: 0 }
    : {
      ...S.screen, left: pct(sc.x - region.x, region.w), top: pct(sc.y - region.y, region.h),
      width: pct(sc.w, region.w), height: pct(sc.h, region.h),
      ...(drawing.screenGround && { background: drawing.screenGround }),
    };

  const device = (
      <div role="group" aria-label={thumb ? `${drawing.name}: live screen` : drawing.name} style={deviceStyle}
        inert={thumb} data-testid="dev-device" onClick={thumb && pictureView ? () => select(pictureView.id) : undefined}>
        {!thumb && svgFor(region, pictureView?.id)}
        <div ref={screenRef} className="dev-screen" data-testid="dev-screen" style={screenStyle}>
          <div className="dev-screen-px" data-testid="dev-screen-px" data-render={render?.crisp ? 'crisp' : 'smooth'}
            style={render ? { ...S.px, left: render.x, top: render.y, width: render.w, height: render.h } : { ...S.px, inset: 0 }}>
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
        {drawing.over && !thumb && (
          <svg viewBox={`${region.x} ${region.y} ${region.w} ${region.h}`} style={S.over} aria-hidden="true">
            <svg x={drawing.over.within.x} y={drawing.over.within.y} width={drawing.over.within.w} height={drawing.over.within.h}
              viewBox={`${drawing.over.within.x} ${drawing.over.within.y} ${drawing.over.within.w} ${drawing.over.within.h}`}>
              <image href={drawing.over.src} x={drawing.over.box.x} y={drawing.over.box.y}
                width={drawing.over.box.w} height={drawing.over.box.h} preserveAspectRatio="none" />
            </svg>
          </svg>
        )}
      </div>
  );
  const overlay = hardware && drawing.Overlay && <drawing.Overlay hardware={hardware} />;

  if (!views || !view) {
    return (
      <div className="dev-stage" style={{ ...THEME, ...S.fill }}>
        {device}
        {overlay}
      </div>
    );
  }

  const panel = (id: string) => ({
    role: 'tabpanel', id: viewPanelId(idBase, id), 'aria-labelledby': viewTabId(idBase, id),
  });
  // The tree keeps one shape in every view, so the picture is never remounted.
  return (
    <div className="dev-stage dev-stage-views" data-view={view.id} style={{ ...THEME, ...S.views }}>
      <DeviceViewBar
        idBase={idBase}
        views={views}
        current={view.id}
        onSelect={select}
        zoom={view.screen && view.zoom
          ? { label: view.zoom.label, on: zoomed, toggle: () => setZoomed((z) => !z) }
          : undefined}
        tools={hardware && drawing.Tools ? <drawing.Tools hardware={hardware} /> : null}
      />
      {view.box && !view.screen && (
        <div {...panel(view.id)} className="dev-view-main">
          <div role="group" aria-label={`${drawing.name}, ${view.label.toLowerCase()}`}
            style={fit(view.box.w, view.box.h)}>
            {svgFor(view.box, view.id)}
          </div>
        </div>
      )}
      {!view.box && (
        <div {...panel(view.id)} className="dev-view-main dev-view-page" data-key-owner="">
          {Service && <Service flags={flags} act={(a) => hardware?.act(a)} hardware={hardware ?? undefined} />}
        </div>
      )}
      <div {...(thumb ? {} : panel(view.id))} className={thumb ? 'dev-view-thumb' : 'dev-view-main'}>
        {device}
        {thumb && pictureView && (
          <button type="button" className="dev-view-btn" data-key-owner="" onClick={() => select(pictureView.id)}>
            Live screen: back to the {pictureView.label.toLowerCase()}
          </button>
        )}
      </div>
      {overlay}
    </div>
  );
}

const intersects = (a: Box, b: Box) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;

const S: Record<string, CSSProperties> = {
  fill: {
    position: 'absolute', inset: 0, containerType: 'size', display: 'flex', flexDirection: 'column',
    alignItems: 'center', justifyContent: 'safe center', overflow: 'auto', paddingBlock: 4,
  },
  device: { position: 'relative', flex: '0 0 auto' },
  svg: { position: 'absolute', inset: 0, width: '100%', height: '100%', display: 'block', overflow: 'visible' },
  // A view shows a region of the drawing: what lies outside it is cut off.
  svgClip: { position: 'absolute', inset: 0, width: '100%', height: '100%', display: 'block', overflow: 'hidden' },
  over: { position: 'absolute', inset: 0, width: '100%', height: '100%', pointerEvents: 'none' },
  views: {
    position: 'absolute', inset: 0, containerType: 'size', display: 'flex', flexDirection: 'column', overflow: 'hidden',
  },
  // The picture sits exactly on the drawn panel; overlays inside it (connect
  // spinner, power-on) are absolutely placed and stay within the panel.
  touch: { position: 'absolute', inset: 0, zIndex: 5, touchAction: 'none', cursor: 'pointer' },
  screen: { position: 'absolute', overflow: 'hidden', background: '#15171a' },
  // The picture's own box inside the drawn screen (deviceScreenScale.ts).
  px: { position: 'absolute', overflow: 'hidden' },
  // Over the picture (and its connect overlays) while the device is not usable:
  // it takes the pointer, and says why.
  wait: {
    position: 'absolute', inset: 0, zIndex: 6, touchAction: 'none', cursor: 'progress', background: 'rgba(0, 0, 0, 0.2)',
    display: 'flex', alignItems: 'flex-end', justifyContent: 'center', paddingBottom: '6%',
    color: '#f1efe8', font: '600 clamp(10px, 2.2cqw, 18px) Arial, Helvetica, sans-serif',
    textShadow: '0 1px 2px #000',
  },
};
