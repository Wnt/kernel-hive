// The M477's small tools in the view switcher's bar: the printed pages and the
// printer's sound.
import type { DeviceHardware } from '../deviceTypes';
import { PrintedPagesButton } from './PrintedPagesButton';
import { SoundToggle } from './sound/SoundToggle';

export function M477Tools({ hardware }: { hardware: DeviceHardware }) {
  return (
    <>
      <PrintedPagesButton hardware={hardware} />
      <SoundToggle hardware={hardware} />
    </>
  );
}
