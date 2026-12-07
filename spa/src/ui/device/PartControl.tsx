// ============================================================================
//  PartControl — one hardware part of a device drawing as a control
//  ---------------------------------------------------------------------------
//  The part itself is drawn by the outline (in whatever state it is in); this
//  is only its hit box: an invisible rectangle holding a native button, so the
//  part is in the Tab order, has an accessible name saying what a press does
//  NOW ("Front door: open it"), and is activated by click, tap, Enter or
//  Space. A press is one action of the hardware port, not a key edge — there
//  is nothing to hold, so no pointer capture and no release.
//
//  The button carries the drawn keys' input class: StreamView's physical-key
//  forwarder already knows that Enter/Space on such a control are its own
//  activation and must not ALSO reach the guest as keysyms (deviceTypes.ts).
// ============================================================================

import { DEVICE_KEY_INPUT_CLASS, type DevicePartState } from './deviceTypes';

export function PartControl({
  id, state, attention, onAct,
}: {
  id: string;
  state: DevicePartState;
  /** The hardware asks the visitor to handle this part (drawn pulsing). */
  attention: boolean;
  onAct: () => void;
}) {
  const { x, y, w, h } = state.box;
  return (
    <g data-part={id} data-state={state.when} className={attention ? 'dev-part dev-part-attn' : 'dev-part'}>
      <title>{state.label}</title>
      <rect x={x} y={y} width={w} height={h} rx={7} fill="transparent" />
      <foreignObject x={x} y={y} width={w} height={h}>
        <input
          type="button"
          className={DEVICE_KEY_INPUT_CLASS}
          aria-label={state.label}
          value=""
          onClick={onAct}
          onContextMenu={(e) => e.preventDefault()}
        />
      </foreignObject>
    </g>
  );
}
