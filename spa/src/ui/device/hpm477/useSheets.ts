import { useSyncExternalStore } from 'react';
import type { DeviceHardware } from '../deviceTypes';
import type { M477Hardware } from './hardware';
import type { SheetsPort, SheetsView } from './sheetsStore';

const NONE: SheetsView = { listing: [], viewer: null };
const NO_PORT: SheetsPort = {
  subscribe: () => () => {},
  snapshot: () => NONE,
  open: () => {},
  show: () => {},
  close: () => {},
};

/** The printed-sheets port of an M477 hardware port; an inert one for any other. */
const sheetsPortOf = (hw: DeviceHardware | null | undefined): SheetsPort =>
  (hw as Partial<M477Hardware> | null | undefined)?.sheets ?? NO_PORT;

export function useSheets(hw: DeviceHardware | null | undefined): [SheetsView, SheetsPort] {
  const port = sheetsPortOf(hw);
  return [useSyncExternalStore(port.subscribe, port.snapshot), port];
}
