// ============================================================================
//  DeviceViewBar — the view switcher of a device drawing with several views
//  ---------------------------------------------------------------------------
//  "Front · Back · Service" as an ARIA tab list (arrow keys, Home and End move
//  between the tabs), an optional zoom toggle for the current view, and the
//  drawing's own small tools (the hpm477 "Printed pages"). The bar owns the
//  keyboard while one of its controls has focus (data-key-owner, see
//  keyboardLock.ts isTypingField): no key pressed here reaches the guest.
// ============================================================================

import type { KeyboardEvent, ReactNode } from 'react';
import { viewPanelId, viewTabId, type DeviceView } from './deviceTypes';

export function DeviceViewBar({
  idBase, views, current, onSelect, zoom, tools,
}: {
  idBase: string;
  views: DeviceView[];
  current: string;
  onSelect: (id: string) => void;
  /** The current view's closer look, when it has one. */
  zoom?: { label: string; on: boolean; toggle: () => void };
  tools?: ReactNode;
}) {
  const onKeyDown = (e: KeyboardEvent<HTMLDivElement>) => {
    const at = views.findIndex((v) => v.id === current);
    const to = e.key === 'ArrowRight' ? at + 1 : e.key === 'ArrowLeft' ? at - 1
      : e.key === 'Home' ? 0 : e.key === 'End' ? views.length - 1 : null;
    if (to == null) return;
    e.preventDefault();
    const next = views[(to + views.length) % views.length];
    onSelect(next.id);
    document.getElementById(viewTabId(idBase, next.id))?.focus();
  };
  return (
    <div className="dev-view-bar" data-key-owner="" data-testid="dev-view-bar">
      <div role="tablist" aria-label="Views" className="dev-view-tabs" onKeyDown={onKeyDown}>
        {views.map((v) => (
          <button
            key={v.id}
            type="button"
            role="tab"
            id={viewTabId(idBase, v.id)}
            aria-selected={v.id === current}
            aria-controls={viewPanelId(idBase, v.id)}
            tabIndex={v.id === current ? 0 : -1}
            className="dev-view-tab"
            data-view={v.id}
            onClick={() => onSelect(v.id)}
          >
            {v.label}
          </button>
        ))}
      </div>
      {(zoom || tools) && (
        <div className="dev-view-tools">
          {zoom && (
            <button type="button" className="dev-view-btn" aria-pressed={zoom.on} onClick={zoom.toggle}
              data-testid="dev-view-zoom">
              {zoom.label}
            </button>
          )}
          {tools}
        </div>
      )}
    </div>
  );
}
