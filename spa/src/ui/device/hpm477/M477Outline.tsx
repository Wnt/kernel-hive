// The M477 outline as the page draws it: the generated drawing (Outline.tsx),
// its front-view control panel drawn again at PANEL_SCALE over itself
// (geometry.ts), and what the export has no layer for — the three panel keys
// on that panel. The export draws them there as three lamps (L-mini-keys, hidden
// by deviceStage.css); the page shows the panel view's own key glyphs at the
// front panel's scale instead, as references to them (<use>), so the glyphs
// stay the generated ones. Lit, like the panel's, while the unit runs.
import type { DeviceFlags } from '../deviceTypes';
import { FRONT_PANEL_TRANSFORM, PANEL_ASSEMBLY_TRANSFORM } from './geometry';
import { HpM477Outline } from './Outline';

const KEY_GLYPHS = ['key-back', 'key-home', 'key-help'];

export function M477Outline({ flags }: { flags?: DeviceFlags }) {
  return (
    <g className="m477">
      <HpM477Outline flags={flags} />
      <use href="#front-panel" transform={PANEL_ASSEMBLY_TRANSFORM} data-testid="m477-front-panel" />
      {flags?.lcdOn && (
        <g transform={FRONT_PANEL_TRANSFORM} data-testid="m477-front-keys">
          {KEY_GLYPHS.map((id) => <use key={id} href={`#${id}`} />)}
        </g>
      )}
    </g>
  );
}
