// The M477 outline as the page draws it: the generated drawing (Outline.tsx)
// and its front-view control panel drawn again at PANEL_SCALE over itself
// (geometry.ts). The export's own key glyphs (layer L-mini-keys, lit while the
// unit runs) are drawn again with it, as a reference to the generated layer.
import type { DeviceFlags } from '../deviceTypes';
import { PANEL_ASSEMBLY_TRANSFORM } from './geometry';
import { HpM477Outline } from './Outline';

export function M477Outline({ flags }: { flags?: DeviceFlags }) {
  return (
    <g className="m477">
      <HpM477Outline flags={flags} />
      <use href="#front-panel" transform={PANEL_ASSEMBLY_TRANSFORM} data-testid="m477-front-panel" />
      {flags?.lcdOn && <use href="#L-mini-keys" transform={PANEL_ASSEMBLY_TRANSFORM} data-testid="m477-front-keys" />}
    </g>
  );
}
