// The printer's sound switch and volume, in the view switcher's bar (beside
// "Printed pages"). The choice is remembered (soundStore.ts). The browser
// lets the sound start at the first press anywhere on the page, so the button
// must not change its text or width then: the row is centred, and "Printed
// pages" would slide out from under the very press that caused it. That the
// sound waits is said in the tooltip only.
import { useSyncExternalStore } from 'react';
import type { DeviceHardware } from '../../deviceTypes';
import type { SoundPort, SoundView } from './soundStore';

const OFF: SoundView = { on: false, volume: 0, waiting: false, supported: false };
const NO_PORT: SoundPort = { subscribe: () => () => {}, snapshot: () => OFF, setOn: () => {}, setVolume: () => {} };

const soundPortOf = (hw: DeviceHardware): SoundPort => (hw as { sound?: SoundPort }).sound ?? NO_PORT;

export function SoundToggle({ hardware }: { hardware: DeviceHardware }) {
  const port = soundPortOf(hardware);
  const v = useSyncExternalStore(port.subscribe, port.snapshot, port.snapshot);
  if (!v.supported) return null;
  return (
    <span className="m477-sound" data-testid="m477-sound">
      <button
        type="button"
        className="dev-view-btn m477-sound-btn"
        aria-pressed={v.on}
        data-testid="m477-sound-toggle"
        title={`The printer's own noises: motors, paper, doors${v.on && v.waiting ? '. They start at your first click' : ''}`}
        onClick={() => port.setOn(!v.on)}
      >
        {v.on ? 'Sound on' : 'Sound off'}
      </button>
      <input
        type="range"
        min={0}
        max={100}
        step={5}
        disabled={!v.on}
        aria-label="Printer sound volume"
        className="m477-sound-vol"
        data-testid="m477-sound-volume"
        value={Math.round(v.volume * 100)}
        onChange={(e) => port.setVolume(Number(e.currentTarget.value) / 100)}
      />
    </span>
  );
}
