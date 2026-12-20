// "Printed pages (N)": the M477's printed sheets, one small button in the view
// switcher's bar. It opens the sheet viewer on every sheet printed since the
// unit last started, newest first; the viewer's strip lists them all and marks
// those still lying in the output bin (SheetViewer.tsx).
import type { DeviceHardware } from '../deviceTypes';
import { useSheets } from './useSheets';

export function PrintedPagesButton({ hardware }: { hardware: DeviceHardware }) {
  const [{ listing }, sheets] = useSheets(hardware);
  const n = listing.length;
  return (
    <button
      type="button"
      className="dev-view-btn"
      data-testid="m477-printed-pages"
      disabled={n === 0}
      title={n === 0 ? 'Nothing has been printed since the printer last started' : undefined}
      onClick={() => sheets.open(listing, 0, 'list')}
    >
      Printed pages ({n})
    </button>
  );
}
