// ============================================================================
//  ServicePanel — the M477's "Printer service": the features no drawn part has
//  ---------------------------------------------------------------------------
//  The page's Service view (DeviceStage), open to every invited visitor: arm a
//  jam, set the toner, ring the line or send a fax tone, scan. Doors, trays,
//  bin, feeder, cord and the power button are on the Front and Back views of
//  the drawing; the printed pages are the "Printed pages" button of the view
//  switcher. The view owns the keyboard (data-key-owner on its panel), so no
//  key pressed on these controls reaches the guest. Calls are service.ts's;
//  the port (hardware.ts) sends them.
// ============================================================================

import type { DeviceAction, DeviceFlags, DeviceHardware } from '../deviceTypes';
import { JAM_CHOICES, PHONE_CHOICES, SCAN_CHOICES, SUPPLY_CHOICES } from './service';

const CLS = 'dev-svc-btn';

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

export function ServicePanel({ flags, act }: {
  flags: DeviceFlags; act: (a: DeviceAction) => void; hardware?: DeviceHardware;
}) {
  const live = !!flags.svcRunning;
  return (
    <section className="dev-svc" aria-label="Printer service" data-testid="m477-service">
      <h2>Printer service</h2>
      {!live && <p className="dev-svc-note" role="status">The printer is off. Use its power button on the Front view.</p>}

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
