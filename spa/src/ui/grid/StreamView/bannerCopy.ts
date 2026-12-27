import type { StreamBannerState, StreamExitReason } from '../../../three/streamClient';
import { exitReasonCopy } from './exitReason';

// ---------------------------------------------------------------------------
//  bannerCopy — the connection banner's words, as a pure derivation.
//
//  'reconnecting' shows the cause-specific disconnect line; a 'spotty' banner
//  while the LOCAL device is throttled is relabelled "Device under load" so a
//  client-side stall is not mislabelled a network problem.
// ---------------------------------------------------------------------------
export function bannerCopy({
  restoreReconnect, restoring, bannerState, decoderUnsupported, deviceUnderLoad, exitReason,
}: {
  restoreReconnect: boolean;
  restoring: boolean;
  bannerState: StreamBannerState | null;
  decoderUnsupported: boolean;
  deviceUnderLoad: boolean;
  exitReason: StreamExitReason | null;
}): { bannerText: string; bannerIsDevice: boolean } {
  const bannerText =
    restoreReconnect
      ? (restoring ? 'Restoring…' : 'Reconnecting…')
      : decoderUnsupported
      ? "This browser can't play the live stream — the required video decoder (WebCodecs) or codec isn't supported. Open the gallery in Chrome, or on a desktop browser."
      : bannerState === 'reconnecting'
      ? (exitReasonCopy(exitReason) ?? 'Reconnecting…')
      // 'device-load' is the CLIENT's own verdict from its decode queue /
      // paint-freeze score (streamClient/scoring.ts). It outranks the
      // PressureObserver relabel below because it works everywhere:
      // PressureObserver is Chrome-desktop-only, so on the machines that
      // actually struggle — a tab full of tiles on a laptop — `deviceUnderLoad`
      // stayed false and the visitor was told their CONNECTION was spotty.
      : bannerState === 'device-load' || deviceUnderLoad
        ? 'Device under load'
        : 'Spotty connection';
  return {
    bannerText,
    bannerIsDevice: bannerState === 'device-load' || (bannerState === 'spotty' && deviceUnderLoad),
  };
}

/** After this long a restore is not a checkpoint coming back but a machine starting again. */
const SLOW_RESTORE_MS = 8000;

/** What follows "Restoring…" once it takes long: short enough for a phone's one-line banner. */
export function slowRestoreCopy(ms: number): string {
  return ms < SLOW_RESTORE_MS ? '' : `The machine is starting (${Math.floor(ms / 1000)} s)`;
}
