// ============================================================================
//  deviceScreenGate — a drawn screen that waits for its device
//  ---------------------------------------------------------------------------
//  Some devices are up long before they are usable: the HP M477 reports Ready
//  and then runs far below real time for about a minute, so a touch in that
//  window takes seconds to show (or a drag arrives as a tap). A drawing that
//  declares `screenReady` takes no pointer on its screen while the hardware
//  port says the device is starting and not yet ready; StreamView treats it as
//  pointerless meanwhile and DeviceStage covers the screen with a "starting"
//  note. Only a known start covers it: a port that has not answered yet, a
//  device that is off, or one asleep (a touch is what wakes it) takes input.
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
 *  waits for its device and the hardware port says it is starting, not ready. */
export function screenReady(drawing: DeviceDrawing | null | undefined, hasPort: boolean, flags: DeviceFlags): boolean {
  const gate = drawing?.screenReady;
  return !gate || !hasPort || !!flags[gate.flag] || !flags[gate.starting];
}

export function useDeviceScreenReady(
  drawing: DeviceDrawing | null | undefined, hardware: DeviceHardware | null | undefined,
): boolean {
  return screenReady(drawing, !!hardware, useDeviceFlags(hardware));
}
