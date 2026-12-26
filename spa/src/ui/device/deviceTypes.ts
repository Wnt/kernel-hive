// ============================================================================
//  deviceTypes — the data model of a DEVICE DRAWING station page
//  ---------------------------------------------------------------------------
//  Some exhibits are a whole object in the hand, not a screen on a desk: a
//  Communicator's keys ARE its interface, and a generic on-screen keyboard
//  under a letterboxed picture says nothing about the machine. A device
//  drawing presents such a station as a line drawing of the device, with the
//  live picture composited into the drawn display and EVERY drawn key a real
//  control (press = key down, release = key up, so the guest sees a hold).
//
//  A drawing is pure data plus one static outline component: the key
//  geometry, the legends and the keysym each key sends. DeviceStage renders
//  any drawing; deviceSender turns presses into paced key edges. A new
//  handheld adds a drawing and registers it in deviceRegistry.ts — nothing in
//  the station page changes.
//
//  Wire vocabulary is the same as the on-screen keyboard's (keyTypes.ts): X11
//  keysyms, translated client-side to XT set-1 scancodes by
//  guestQuirks.keysymToScancode.
// ============================================================================

import type { ComponentType } from 'react';

/** An axis-aligned box in the drawing's viewBox units. */
export interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

/** A small line glyph drawn on a key (arrows, the Chr function icons). */
export type Glyph =
  | 'tab' | 'enter' | 'backspace' | 'shift'
  | 'up' | 'down' | 'left' | 'right'
  | 'zoomIn' | 'zoomOut' | 'bluetooth' | 'infrared' | 'brightness' | 'sync' | 'help';

/** How a drawn key behaves.
 *  - 'char': types characters — base / Shift / Chr legends, each SENT as the
 *    character it shows (contract rule 1), so what the visitor reads is what
 *    the guest gets whatever the guest's own keyboard layout is;
 *  - 'key' : a non-printable key sent as its own keysym, held while pressed;
 *  - 'mod' : Shift / Ctrl / Chr — tap to latch for the next key, or hold it
 *    while pressing another key (multi-touch), like the device. */
type DeviceKeyKind = 'char' | 'key' | 'mod';

export interface DeviceKey {
  /** Stable id — the keymap contract's id for this key (e.g. `app.desk`, `k4`). */
  id: string;
  kind: DeviceKeyKind;
  /** The key's own keysym: what the key sends as a POSITIONAL press — for a
   *  'key' or 'mod' always, for a 'char' key while Ctrl or Chr is held (the
   *  device maps held-modifier chords by position). */
  keysym: number;
  /** Hit box; the key is drawn as a rounded rect of this box. */
  box: Box;
  /** A joystick zone is drawn by its device's outline, not as a keycap:
   *  'none' renders only the invisible hit target and the pressed highlight. */
  cap?: 'rect' | 'none';
  /** Optional silhouette in local (0…w, 0…h) coordinates, inside box. */
  outline?: string;
  /** Printed text of a named key (Esc, Ctrl, Menu, Desk…). */
  label?: string;
  /** The key's main line glyph, in place of or beside the label. */
  glyph?: Glyph;
  /** 'char' keys: the unshifted character (printed as `shownBase` when set). */
  base?: string;
  /** Printed form of the base legend when it differs (letters print capitals). */
  shownBase?: string;
  /** 'char' keys: the Shift character (upper-right legend). */
  shift?: string;
  /** The Chr character (the device prints these blue). */
  chr?: string;
  /** The character Chr+Shift types, when it differs from `chr` (Ø, Æ). */
  chrShift?: string;
  /** What the key sends in place of its keysym or character: several keys at
   *  once, by their keysyms, whatever is held (`chrChord` while Chr is). */
  chord?: number[];
  chrChord?: number[];
  /** A Chr FUNCTION with no character (zoom, Bluetooth, brightness…): drawn
   *  as a blue glyph and sent positionally with Chr held. */
  chrGlyph?: Glyph;
  /** Long name for the tooltip / accessible label. */
  hint: string;
  /** Physical-keyboard codes (KeyboardEvent.code) that press this same key —
   *  shown in the tooltip and lit on the drawing when pressed. */
  codes?: string[];
  /** Printed in the device's Chr colour (the Chr key itself). */
  chrColour?: boolean;
}

/** A modifier's role for the send engine. */
export type ModRole = 'shift' | 'ctrl' | 'chr';

export interface DeviceDrawing {
  id: string;
  /** Accessible name of the whole device (e.g. "Nokia 9300 Communicator"). */
  name: string;
  /** 'none': the real device has no pointer (no mouse, no pen, no touch
   *  digitizer) — a browser click/drag/wheel on the stream is never forwarded
   *  as a guest pointer event, and the stream element shows no pointer-capture
   *  cursor. The drawn keys and the physical keyboard remain the only input;
   *  clicking the stream still focuses the page (no listener suppresses the
   *  browser's own default). Omit for a device that DOES have one (a stylus
   *  or touchscreen handheld would set nothing here, or a future 'touch'). */
  pointer?: 'none';
  /** How a click/tap/swipe on the drawn screen reaches the device.
   *  - 'stream' (default): the stream's own pointer path;
   *  - 'hardware': the panel has no pointer handler behind the stream yet, so
   *    the gesture becomes one `touch` call of the hardware port, in the
   *    panel's pixel space (`screenPixels`); the stream's pointer is off.
   *  Flip the data to 'stream' once the stream's pointer reaches the panel. */
  touch?: 'hardware' | 'stream';
  /** Its keys are a few buttons and no keyboard to type on. */
  buttons?: boolean;
  /** A print that lies over the live picture and lets the pointer through: the
   *  PalmPilot's pen strip. Cut off at `within`, the opening of the case. */
  over?: { src: string; box: Box; within: Box };
  /** The panel where no picture is, when it is not dark. */
  screenGround?: string;
  /** The panel's own pixel size: the picture is then drawn at a whole multiple of
   *  it where one fits, and `touch: 'hardware'` counts in it. */
  screenPixels?: { w: number; h: number };
  /** The screen takes no pointer while the hardware port says `starting` and
   *  not yet `flag` (deviceScreenGate.ts); it is covered then, showing `label`.
   *  Before the port answers, off, or asleep, the screen takes the pointer. */
  screenReady?: { flag: string; starting: string; label: string };
  viewBox: { w: number; h: number };
  /** Where the live picture goes, in viewBox units. Its aspect must equal the
   *  stream's (test-enforced per drawing) so the picture fills it exactly. */
  screen: Box;
  /** Every interactive key. Order is paint order. */
  keys: DeviceKey[];
  /** Which key id is which modifier role. */
  mods: Record<string, ModRole>;
  /** Hardware parts that are controls but not keys (a door, a paper tray, an
   *  output bin, a phone cord): each press asks the station's hardware port
   *  for an ACTION instead of sending a keysym. Order is paint order. */
  parts?: DevicePart[];
  /** A page of controls for features that have no place on the drawing (the
   *  hpm477 "Printer service"): the content of a view without a `box`, given
   *  the hardware flags and the action sender. */
  Service?: ComponentType<{ flags: DeviceFlags; act: (a: DeviceAction) => void; hardware?: DeviceHardware }>;
  /** Separate views of the device (front, back, service), shown one at a time
   *  behind a view switcher; the first is the default. Absent: the whole
   *  drawing is one view. */
  views?: DeviceView[];
  /** Small controls in the view switcher's bar (the hpm477 "Printed pages"). */
  Tools?: ComponentType<{ hardware: DeviceHardware }>;
  /** A layer over the whole stage, opened by the hardware port (the hpm477
   *  printed-sheet viewer). Rendered once, outside the drawing's layout. */
  Overlay?: ComponentType<{ hardware: DeviceHardware }>;
  /** The static line drawing under the keys (body, hinge, bezel, grille…).
   *  A drawing with state-driven layers (an open door, sheets in the bin)
   *  reads the hardware flags it is given and shows the layers that hold. */
  Outline: ComponentType<{ flags?: DeviceFlags }>;
}

/** One view of a device with several (DeviceStage shows one at a time).
 *  - with `box` and `screen`: the region of the drawing with the live picture
 *    in it, and every key and part that lies in the region;
 *  - with `box` only: another side of the device (its parts, no picture: the
 *    picture is then a small read-only thumbnail under it);
 *  - without `box`: the drawing's Service page (picture thumbnail likewise). */
export interface DeviceView {
  id: string;
  /** The switcher's label ("Front"). */
  label: string;
  box?: Box;
  /** The live picture (`DeviceDrawing.screen`, which must lie inside `box`) is in this view. */
  screen?: boolean;
  /** A closer look at part of this view (the control panel), offered as a toggle. */
  zoom?: { label: string; box: Box };
}

/** DOM ids of a view's tab and panel (DeviceViewBar / DeviceStage). */
export const viewTabId = (base: string, id: string) => `${base}-tab-${id}`;
export const viewPanelId = (base: string, id: string) => `${base}-panel-${id}`;

// ----------------------------------------------------------------------------
//  HARDWARE PARTS — controls with an action, and the state behind them
//  ---------------------------------------------------------------------------
//  A printer has few keys and many parts a visitor handles: doors, trays, the
//  output bin with the printed sheets, the document feeder, a phone cord.
//  They are not keyboard input, so they do not travel as keysyms: a part names
//  a CALL of the station's hardware port and a JSON body. What a part does —
//  and whether it is there at all — depends on the hardware's state (a closed
//  door opens, an open one closes; a jammed sheet can be pulled only while the
//  door in front of it is open), so each part lists STATES keyed by a flag,
//  and the port publishes the flags.
// ----------------------------------------------------------------------------

/** Named booleans describing the hardware now (`doorOpen`, `bin2`…). A flag
 *  that is absent is false. */
export type DeviceFlags = Readonly<Record<string, boolean>>;

/** What pressing a part asks the hardware port to do. */
export interface DeviceAction {
  /** The port's call (e.g. `door`, `tray`, `take`). */
  call: string;
  body?: Record<string, unknown>;
  /** Ask the visitor first (text of the question). */
  confirm?: string;
}

/** One state of a part: while flag `when` holds, the part is a control with
 *  this hit box, this accessible name and this action. */
export interface DevicePartState {
  when: string;
  box: Box;
  label: string;
  action: DeviceAction;
}

export interface DevicePart {
  id: string;
  /** The first state whose flag holds is the live one; none = not a control now. */
  states: DevicePartState[];
  /** A flag that asks the visitor to handle this part (a jam behind the door). */
  attention?: string;
  /** The view (DeviceView id) the part belongs to, for a drawing with views:
   *  it is offered there only. Absent: in any view whose region it lies in. */
  view?: string;
}

/** The station's hardware behind one small port: the live flags and the
 *  actions. DeviceStage knows nothing else about the device. `subscribe` and
 *  `snapshot` follow React's useSyncExternalStore contract (snapshot returns
 *  the SAME object until something changed). */
export interface DeviceHardware {
  subscribe: (onChange: () => void) => () => void;
  snapshot: () => DeviceFlags;
  act: (action: DeviceAction) => void;
}

/** className of the native `<input type="button">` KeyCap mounts inside each
 *  drawn key's SVG hit rectangle (accessible focus/Tab/Enter/Space activation
 *  — see KeyCap.tsx). Shared with StreamView's global physical-key forwarder
 *  (useStreamInput.ts), which must keep forwarding Esc/arrows/F-keys/letters
 *  to the guest while one of these has focus — only Enter/Space are the
 *  control's OWN activation keys and must not also be sent as literal
 *  keysyms (that would double-send: once as the drawn key's real keysym via
 *  onPress/onRelease, once as literal Enter/Space via the forwarder). */
export const DEVICE_KEY_INPUT_CLASS = 'dev-key-input';
