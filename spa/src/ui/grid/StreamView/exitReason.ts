import type { StreamExitReason } from '../../../three/streamClient';

// ---------------------------------------------------------------------------
//  StructuredExitReason (Item 3) — map the streamClient discriminator to a
//  one-line, human disconnect copy shown in the poster/banner. Kept here (UI
//  layer) so streamClient stays copy-free.
// ---------------------------------------------------------------------------
export function exitReasonCopy(reason: StreamExitReason | null | undefined): string | null {
  switch (reason) {
    case 'user-exit': return 'You closed the connection';
    case 'transport-down': return 'The connection was lost';
    case 'ping-timeout': return 'The machine stopped answering';
    case 'stream-stalled': return 'The picture stopped coming';
    case 'no-decode': return 'This browser cannot show the video';
    case 'input-lost': return 'Keys and clicks did not get through';
    case 'device-sleep': return 'Paused while this device was asleep';
    case 'server-finished': return 'The machine closed the connection';
    default: return null;
  }
}
