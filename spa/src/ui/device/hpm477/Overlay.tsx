// The M477's layers over the stage: the printed-sheet viewer and the scanner's
// dialogs. Each shows only while its store says so.
import type { DeviceHardware } from '../deviceTypes';
import { ScannerDialogs } from './ScannerDialogs';
import { SheetViewer } from './SheetViewer';

export function M477Overlay({ hardware }: { hardware: DeviceHardware }) {
  return (
    <>
      <SheetViewer hardware={hardware} />
      <ScannerDialogs hardware={hardware} />
    </>
  );
}
