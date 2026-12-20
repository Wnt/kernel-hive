// The printer's sound switch and volume, in the view switcher's bar (beside
// "Printed pages"). The choice is remembered (soundStore.ts); while the browser
// has not had a click or key press yet the button says the sound waits for one.
import { useSyncExternalStore } from 'react';
import type { DeviceHardware } from '../../deviceTypes';
import type { SoundPort, SoundView } from './soundStore';

const OFF: SoundView = { on: false, volume: 0, waiting: false, supported: false };
const NO_PORT: SoundPort = { subscribe: () => () => {}, snapshot: () => OFF, setOn: () => {}, setVolume: () => {} };

const soundPortOf = (hw: DeviceHardware): SoundPort => (hw as { sound?: SoundPort }).sound ?? NO_PORT;

export function SoundToggle({ hardware }: { hardware: DeviceHardware }) {
  const port = soundPortOf(hardware);
  const v = useSyncExternalStore(port.subscribe, port.snapshot);
  if (!v.supported) return null;
  const label = !v.on ? 'Sound off' : v.waiting ? 'Sound on (click to start)' : 'Sound on';
  return (
    <span className="m477-sound" data-testid="m477-sound">
      <button
        type="button"
        className="dev-view-btn"
        aria-pressed={v.on}
        data-testid="m477-sound-toggle"
        title="The printer's own noises: motors, paper, doors"
        onClick={() => port.setOn(!v.on)}
      >
        {label}
      </button>
      {v.on && (
        <input
          type="range"
          min={0}
          max={100}
          step={5}
          aria-label="Printer sound volume"
          className="m477-sound-vol"
          data-testid="m477-sound-volume"
          value={Math.round(v.volume * 100)}
          onChange={(e) => port.setVolume(Number(e.currentTarget.value) / 100)}
        />
      )}
    </span>
  );
}
