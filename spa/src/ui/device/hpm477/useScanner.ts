import { useSyncExternalStore } from 'react';
import type { DeviceHardware } from '../deviceTypes';
import type { M477Hardware } from './hardware';
import { DEFAULT_SETTINGS } from './scanner';
import type { ScannerPort, ScannerView } from './scannerStore';

const NONE: ScannerView = {
  library: [], glass: null, feeder: [], ready: false, progress: null, scans: [],
  settings: DEFAULT_SETTINGS, dialog: null, sending: false, error: null,
};
const NO_PORT: ScannerPort = {
  subscribe: () => () => {},
  snapshot: () => NONE,
  open: () => {},
  close: () => {},
  putOnGlass: () => Promise.resolve(false),
  loadFeeder: () => Promise.resolve(false),
  lay: () => Promise.resolve(false),
  layPicture: () => Promise.resolve(null),
  settle: () => {},
  scan: () => Promise.resolve(false),
};

/** The scanner port of an M477 hardware port; an inert one for any other. */
const scannerPortOf = (hw: DeviceHardware | null | undefined): ScannerPort =>
  (hw as Partial<M477Hardware> | null | undefined)?.scanner ?? NO_PORT;

export function useScanner(hw: DeviceHardware | null | undefined): [ScannerView, ScannerPort] {
  const port = scannerPortOf(hw);
  return [useSyncExternalStore(port.subscribe, port.snapshot), port];
}
