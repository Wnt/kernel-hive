// ============================================================================
//  deviceScreenGate — a drawn screen that waits for its device
//  ---------------------------------------------------------------------------
//  Some devices are up long before they are usable: the HP M477 reports Ready
//  and then runs far below real time for about a minute, so a touch in that
//  window takes seconds to show (or a drag arrives as a tap). A drawing that
//  declares `screenReady` takes no pointer on its screen until the hardware
//  port publishes the flag; StreamView treats it as pointerless meanwhile and
//  DeviceStage covers the screen with a "starting" note.
// ============================================================================

import { useSyncExternalStore } from 'react';
import type { DeviceDrawing, DeviceFlags, DeviceHardware } from './deviceTypes';

const NO_FLAGS: DeviceFlags = {};
const noFlags = () => NO_FLAGS;
const neverChanges = () => () => {};

/** The flags of a hardware port (none without one), as a React store. */
export function useDeviceFlags(hardware: DeviceHardware | null | undefined): DeviceFlags {
  return useSyncExternalStore(hardware ? hardware.subscribe : neverChanges, hardware ? hardware.snapshot : noFlags);
}

/** Whether the drawn screen takes a pointer now: always, unless the drawing
 *  waits for a flag of its hardware port that does not hold yet. */
export function screenReady(drawing: DeviceDrawing | null | undefined, hasPort: boolean, flags: DeviceFlags): boolean {
  const gate = drawing?.screenReady;
  return !gate || !hasPort || !!flags[gate.flag];
}

export function useDeviceScreenReady(
  drawing: DeviceDrawing | null | undefined, hardware: DeviceHardware | null | undefined,
): boolean {
  return screenReady(drawing, !!hardware, useDeviceFlags(hardware));
}
