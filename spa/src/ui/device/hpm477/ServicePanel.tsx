// ============================================================================
//  ServicePanel — the M477's "Printer service": the features no drawn part has
//  ---------------------------------------------------------------------------
//  Beside the drawing (DeviceStage), open to every invited visitor: arm a jam,
//  set the toner, ring the line or send a fax tone, print a canned document,
//  scan. Doors, trays, bin, feeder, cord and the power button are on the
//  drawing itself. Every control is a native button carrying the drawn keys'
//  input class, so Tab/Enter/Space work and never ALSO reach the guest as keys
//  (deviceTypes.ts DEVICE_KEY_INPUT_CLASS). Calls are service.ts's; the port
//  (hardware.ts) sends them.
// ============================================================================

import { DEVICE_KEY_INPUT_CLASS, type DeviceAction, type DeviceFlags, type DeviceHardware } from '../deviceTypes';
import { M477_DOCUMENTS } from './documents';
import { sheetCaption } from './sheets';
import { useSheets } from './useSheets';
import { JAM_CHOICES, PHONE_CHOICES, SCAN_CHOICES, SUPPLY_CHOICES } from './service';

const CLS = `${DEVICE_KEY_INPUT_CLASS} dev-svc-btn`;

function Btn({ label, on, disabled, pressed, title }: {
  label: string; on: () => void; disabled?: boolean; pressed?: boolean; title?: string;
}) {
  return (
    <input
      type="button"
      className={CLS}
      value={label}
      title={title}
      disabled={disabled}
      aria-pressed={pressed}
      onClick={on}
    />
  );
}

export function ServicePanel({ flags, act, hardware }: {
  flags: DeviceFlags; act: (a: DeviceAction) => void; hardware?: DeviceHardware;
}) {
  const live = !!flags.svcRunning;
  const [{ listing }, sheets] = useSheets(hardware);
  return (
    <section className="dev-svc" aria-label="Printer service" data-testid="m477-service">
      <h2>Printer service</h2>
      {!live && <p className="dev-svc-note" role="status">The printer is off. Use its power button on the drawing.</p>}

      <fieldset>
        <legend>Print a document</legend>
        <div className="dev-svc-row">
          {M477_DOCUMENTS.map((d) => (
            <Btn key={d.id} label={d.label} disabled={!live} on={() => act({ call: 'print', body: { doc: d.id } })} />
          ))}
        </div>
        {flags.svcPrintFailed && (
          <p className="dev-svc-error" role="alert">
            The printer did not take the document. Its print port may be unreachable from here; try again later.
          </p>
        )}
      </fieldset>

      <fieldset>
        <legend>Printed pages</legend>
        {listing.length === 0 ? (
          <p className="dev-svc-note">Nothing has been printed since the printer last started.</p>
        ) : (
          <>
            <p className="dev-svc-note">
              Everything printed since the printer last started, newest first. Pages still in the output bin are marked.
            </p>
            <ul className="dev-svc-sheets" data-testid="m477-printed-list">
              {listing.map((s, i) => (
                <li key={s.key}>
                  <button
                    type="button"
                    className={`${DEVICE_KEY_INPUT_CLASS} dev-svc-thumb`}
                    onClick={() => sheets.open(listing, i, 'list')}
                    aria-label={`Open ${sheetCaption(s, i, listing.length).toLowerCase()}${s.inBin ? ', in the output bin' : ''}`}
                  >
                    <img src={s.pages[0].url} alt="" loading="lazy" width={60} height={85} />
                    {s.pages.length > 1 && <span className="dev-svc-badge">2 sides</span>}
                    {s.inBin && <span className="dev-svc-badge dev-svc-inbin">In bin</span>}
                  </button>
                </li>
              ))}
            </ul>
          </>
        )}
      </fieldset>

      <fieldset>
        <legend>Jam on the next page</legend>
        <p className="dev-svc-note">Arms a jam for page 1 of the next job. Clear it through the doors.</p>
        <div className="dev-svc-row">
          {JAM_CHOICES.map((j) => (
            <Btn key={`${j.kind}/${j.point}`} label={j.label} disabled={!live}
              on={() => act({ call: 'jam', body: { kind: j.kind, page: 1, point: j.point } })} />
          ))}
        </div>
      </fieldset>

      <fieldset>
        <legend>Toner</legend>
        <p className="dev-svc-note">Takes effect at the next power-on.</p>
        <div className="dev-svc-row">
          {SUPPLY_CHOICES.map((s) => (
            <Btn key={s.profile} label={s.label}
              pressed={s.profile === 'toner-low' ? !!flags.svcTonerLow : !flags.svcTonerLow}
              on={() => act({ call: 'supplies', body: { profile: s.profile } })} />
          ))}
        </div>
      </fieldset>

      <fieldset>
        <legend>Phone line</legend>
        <div className="dev-svc-row">
          {PHONE_CHOICES.map((p) => (
            <Btn key={p.id} label={p.label} disabled={!live} on={() => act({ call: 'phone', body: { ...p.body } })} />
          ))}
        </div>
      </fieldset>

      <fieldset>
        <legend>Scan</legend>
        <div className="dev-svc-row">
          {SCAN_CHOICES.map((s) => (
            <Btn key={s.dest} label={s.label} disabled={!flags.svcScanAvailable || !!flags.svcScanBusy}
              on={() => act({ call: 'scan', body: { dest: s.dest } })} />
          ))}
        </div>
        <p className="dev-svc-note" role="status">
          {flags.svcScanBusy ? 'Scanning...' : flags.svcScanDone ? 'The last scan finished.'
            : flags.svcScanFailed ? 'The last scan failed.'
              : flags.svcScanAvailable ? '' : 'Scanning is not available on this unit now.'}
        </p>
      </fieldset>
    </section>
  );
}
