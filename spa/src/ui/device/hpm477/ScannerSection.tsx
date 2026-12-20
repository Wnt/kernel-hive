// ============================================================================
//  ScannerSection — the scanner's block of the service controls (E4)
//  ---------------------------------------------------------------------------
//  Self-contained, so it can sit in whichever view holds the advanced
//  controls: what lies on the glass and in the feeder, the buttons that open
//  the document picker and the scan-to-browser form (ScannerDialogs.tsx), the
//  progress line, and the scans kept (each opens the scans viewer). The
//  drawing's lid and feeder parts open the same pickers (hardware.ts).
// ============================================================================

import { DEVICE_KEY_INPUT_CLASS, type DeviceFlags, type DeviceHardware } from '../deviceTypes';
import { scanCaption, scanProgress, titleOf } from './scanner';
import { useScanner } from './useScanner';

const CLS = `${DEVICE_KEY_INPUT_CLASS} dev-svc-btn`;

function Btn({ label, on, disabled }: { label: string; on: () => void; disabled?: boolean }) {
  return <input type="button" className={CLS} value={label} disabled={disabled} onClick={on} />;
}

export function ScannerSection({ flags, hardware }: { flags: DeviceFlags; hardware?: DeviceHardware }) {
  const [scanner, scan] = useScanner(hardware);
  const canScan = !!flags.svcScanAvailable;
  const fed = scanner.feeder.length;
  return (
      <fieldset data-testid="m477-scanner">
        <legend>Scanner</legend>
        {!canScan ? (
          <p className="dev-svc-note">The scanner takes documents once the printer is on and ready.</p>
        ) : (
          <p className="dev-svc-note" role="status">
            On the glass: {scanner.glass ? titleOf(scanner.library, scanner.glass) : 'nothing'}. In the feeder:{' '}
            {fed ? `${fed} ${fed === 1 ? 'sheet' : 'sheets'}` : 'nothing'}. To copy, tap Copy on the printer&apos;s
            screen and then Start: the copy comes out into the output bin.
          </p>
        )}
        <div className="dev-svc-row">
          <Btn label="Document on the glass…" disabled={!canScan} on={() => scan.open({ kind: 'glass' })} />
          <Btn label="Load the feeder…" disabled={!canScan} on={() => scan.open({ kind: 'feeder' })} />
          <Btn label="Scan to this browser…" disabled={!canScan} on={() => scan.open({ kind: 'scan' })} />
        </div>
        <p className="dev-svc-note" role="status" aria-live="polite" data-testid="m477-scan-status">
          {scanProgress(scanner.progress)}
        </p>
        {scanner.scans.length > 0 && (
          <ul className="dev-svc-sheets" aria-label="Scans" data-testid="m477-scan-list">
            {scanner.scans.map((sc) => (
              <li key={sc.id}>
                <button
                  type="button"
                  className={`${DEVICE_KEY_INPUT_CLASS} dev-svc-thumb`}
                  onClick={() => scan.open({ kind: 'view', id: sc.id })}
                  aria-label={`Open ${scanCaption(sc).toLowerCase()}`}
                >
                  <img src={sc.images[0].url} alt="" loading="lazy" width={60} height={85} />
                  {sc.images.length > 1 && <span className="dev-svc-badge">{sc.images.length} images</span>}
                </button>
              </li>
            ))}
          </ul>
        )}
      </fieldset>
  );
}
