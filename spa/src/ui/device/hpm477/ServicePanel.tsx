// ============================================================================
//  ServicePanel — the M477's "Printer service": the features no drawn part has
//  ---------------------------------------------------------------------------
//  The page's Service view (DeviceStage), open to every invited visitor: arm a
//  jam, set the toner, ring the line or send a fax tone, and the scanner: a
//  document of the library on the glass or in the feeder, a scan to this
//  browser, the scans kept (ScannerSection.tsx, ScannerDialogs.tsx). A copy is
//  the printer's own: Copy on its live screen. Doors, trays, bin, feeder, cord
//  and the power button are on the Front and Back views of the drawing; the
//  printed pages are the "Printed pages" button of the view switcher. The view
//  owns the keyboard (data-key-owner on its panel), so no key pressed on these
//  controls reaches the guest. Calls are service.ts's; the port (hardware.ts)
//  sends them.
// ============================================================================

import type { DeviceAction, DeviceFlags, DeviceHardware } from '../deviceTypes';
import { ScannerSection } from './ScannerSection';
import { JAM_CHOICES, PHONE_CHOICES, SUPPLY_CHOICES } from './service';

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

export function ServicePanel({ flags, act, hardware }: {
  flags: DeviceFlags; act: (a: DeviceAction) => void; hardware?: DeviceHardware;
}) {
  const live = !!flags.svcRunning;
  return (
    <section className="dev-svc" aria-label="Printer service" data-testid="m477-service">
      <h2>Printer service</h2>
      {!live && <p className="dev-svc-note" role="status">The printer is off. Use its power button on the Front view.</p>}

      <fieldset>
        <legend>Jam on the next page</legend>
        <p className="dev-svc-note">The first page of the next job will jam. Open the doors to take it out.</p>
        <div className="dev-svc-row">
          {JAM_CHOICES.map((j) => (
            <Btn key={`${j.kind}/${j.point}`} label={j.label} disabled={!live}
              on={() => act({ call: 'jam', body: { kind: j.kind, page: 1, point: j.point } })} />
          ))}
        </div>
      </fieldset>

      <fieldset>
        <legend>Toner</legend>
        <p className="dev-svc-note">You see the change when the printer is next switched on.</p>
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

      <ScannerSection flags={flags} hardware={hardware} />
    </section>
  );
}
