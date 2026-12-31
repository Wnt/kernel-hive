// ============================================================================
//  keyboardProfiles — per-OS-family special-key layouts for the shared OSK
//  ---------------------------------------------------------------------------
//  Every production streamhost osId maps EXPLICITLY to a family (test-enforced
//  against the generated registry); unknown ids fall back to `generic`, same
//  pattern as guestQuirks.quirksFor.
//
//  Wire rules (see keyTypes.ts + keyboardProfiles.test.ts): every tap/latch/
//  macro keysym here must resolve through guestQuirks.keysymToScancode TODAY,
//  and printable-range keysyms must be unshifted. Keys whose end-to-end guest
//  mapping is unverified are DELIBERATELY absent until their lab-box task
//  passes (a dead key is silent through the whole pipeline):
//    - T1 amiga:  Help + Ctrl+A◀+A▶ reset (host-binding candidates unverified)
//    - T2 solaris: real Sun L-group (Stop/Front/Copy/Paste/Cut/Find/Help via
//      new KEYSYM_TO_SCANCODE rows: XK_Cancel 0xff69→0xE068, XK_Undo 0xff65→
//      0xE007, SunFront 0x1005ff72→0xE00C, SunCopy 0x1005ff73→0xE078,
//      SunPaste 0x1005ff75→0x65, SunCut 0x1005ff76→0xE03C, XK_Find 0xff68→
//      0xE041, XK_Help 0xff6a→0xE075) — until then suncde ships CDE-safe
//      Ctrl-combo equivalents (v1);
//    - T3 atarist: Help (XK_Print 0xff61→0xE037 — the KEYSYM_TO_SCANCODE row
//      exists now, for the PC profiles' PrtSc; the running hatari 2.4.1's own
//      manual documents Print Screen → ST HELP, so only an end-to-end check on
//      the station stands between it and the atarist profile). Undo is
//      VERIFIED 2026-07-17 on the live station: the running hatari 2.4.1 (ps-
//      checked invocation, no --keymap / no hatari.cfg override) documents
//      Scroll Lock → ST UNDO, and an evdev capture on the station confirmed the
//      OSK's scancode 0x46 arrives as KEY_SCROLLLOCK on the input device
//      hatari reads;
//    - T4 android: RESOLVED for Home 2026-07-17 (live-station framebuffer test:
//      KEY_HOME 0xE047 is MOVE_HOME — did NOT leave the search activity;
//      KEY_HOMEPAGE via scancode 0xE032 navigated to the launcher → shipped
//      as XF86HomePage). Back(Esc)/Menu keep their defensible mappings; note
//      Esc did not visibly back out of a focused search field, and qcode
//      ac_back (0xE06A → KEY_BACK) is the candidate if Back misbehaves.
// ============================================================================

import type { KeyAction, KeyDef, KeyRow, MacroStep } from './keyTypes';
import { XK } from '../../three/useStreamControl';

export type Family =
  | 'generic' | 'linux-tty' | 'windows' | 'win3x' | 'dos' | 'os2' | 'xenix'
  | 'suncde' | 'plan9' | 'android' | 'c64' | 'plus4' | 'c128'
  | 'pet' | 'petbusiness' | 'appleii' | 'atarist' | 'amiga'
  | 'zxspectrum' | 'samcoupe' | 'zx81' | 'dragon' | 'trs80m3' | 'kc854' | 'sinclairql'
  | 'zxspectrum' | 'atari800xl' | 'zx81' | 'dragon' | 'trs80m3' | 'kc854' | 'sinclairql'
  | 'bbcmicro' | 'armeval' | 'alto' | 'xerox-dwarf' | 'xerox-star'
  | 'classicmac' | 'classicmac128' | 'applegs' | 'its' | 'bsd-tty' | 'tn3270'
  | 'multics' | 'cray' | 'nokia9300' | 'apollo' | 'pc' | 'windows-es40' | 'dos-xt' | 'olo';

// ---- row builders ---------------------------------------------------------

const key = (id: string, label: string, action: KeyAction, extra: Partial<KeyDef> = {}): KeyDef =>
  ({ id, label, action, ...extra });
export const tap = (id: string, label: string, keysym: number, extra: Partial<KeyDef> = {}): KeyDef =>
  key(id, label, 'tap', { keysym, ...extra });
export const latch = (id: string, label: string, keysym: number, hint?: string): KeyDef =>
  key(id, label, 'latch', { keysym, hint });
export const ch = (c: string): KeyDef => key(`ch-${c}`, c, 'char', { char: c });
export const macro = (id: string, label: string, steps: MacroStep[], extra: Partial<KeyDef> = {}): KeyDef =>
  key(id, label, 'macro', { steps, ...extra });

export const dn = (keysym: number): MacroStep => ({ keysym, down: true });
export const up = (keysym: number): MacroStep => ({ keysym, down: false });
export const press = (keysym: number): MacroStep[] => [dn(keysym), up(keysym)];

// XF86HomePage — resolves to scancode 0xE032 (KEY_HOMEPAGE in a Linux guest),
// the key Android's Generic.kl binds to launcher HOME. Lab-verified 2026-07-17
// on the live android station (KEY_HOME 0xE047 is MOVE_HOME there — wrong key).
export const XF86_HOMEPAGE = 0x1008ff18;

// The XK table has NO F-key constants — F-keys are numeric XK_F1 + n − 1.
export const F = (n: number): number => 0xffbe + (n - 1);
export const fkeyRow = (from: number, to: number): KeyRow => {
  const row: KeyRow = [];
  for (let n = from; n <= to; n++) row.push(tap(`f${n}`, `F${n}`, F(n)));
  return row;
};

/** C= held across a C — the Plus/4 suite's "open the command prompt" chord. */
export const CBM_C: MacroStep[] = [dn(XK.Tab), ...press(0x63), up(XK.Tab)];

/** RESTORE pressed while RUN/STOP is held: the Commodore warm start. Neither key does it alone. */
export const RUNSTOP_RESTORE: MacroStep[] = [dn(XK.Escape), ...press(XK.Prior), up(XK.Escape)];

/** ZX Spectrum SYMBOL SHIFT (host right shift) held across one unshifted key. */
export const sym = (id: string, label: string, c: string): KeyDef =>
  macro(id, label, [dn(XK.Shift_R), ...press(c.charCodeAt(0)), up(XK.Shift_R)],
    { hint: `SYMBOL SHIFT + ${c.toUpperCase()}` });
/** ZX Spectrum CAPS SHIFT (host left shift) held across one unshifted key. */
export const caps = (id: string, label: string, c: string): KeyDef =>
  macro(id, label, [dn(XK.Shift_L), ...press(c.charCodeAt(0)), up(XK.Shift_L)],
    { hint: `CAPS SHIFT + ${c.toUpperCase()}` });

/**
 * A whole BASIC keyword typed as ONE macro, then RETURN.
 *
 * Only for the armeval exhibit, and it works there for a specific reason: the
 * host BBC's MOS has CAPS LOCK on at reset — so the LOWERCASE keysyms below
 * (unshifted, as the profile invariant requires) arrive at the machine upper
 * case, which is what BASIC's tokeniser wants. The steps go out through the
 * normal sendKey path, so streamhost's per-station SH_KEY_MIN_HOLD_MS/GAP_MS
 * pacing applies to them exactly as it does to hand-typed keys.
 *
 * IT CANNOT CARRY A `*` COMMAND. On this machine `*` is not where a US PC puts
 * it (registry keyboard.charMap maps it to the `"` KEY, i.e. Shift+apostrophe),
 * and a macro step is a bare keysym: the profile invariant rightly rejects
 * shifted printables because sendKey discards the shift flag, and the charMap
 * is applied only on the demoProgram path. So `*HELP` and `*CAT` — both real,
 * both measured on the machine, both in docs/guests/armeval.md — are NOT
 * buttons here. A dead button is worse than a missing one.
 */
export const cmd = (id: string, label: string, text: string, hint: string): KeyDef =>
  macro(id, label,
    [...text.toLowerCase().split('').flatMap((c) => press(c.charCodeAt(0))), ...press(XK.Return)],
    { hint });

/** mod↓ · key↓↑ · mod↑ */
export const chord = (id: string, label: string, mod: number, keysym: number, hint?: string): KeyDef =>
  macro(id, label, [dn(mod), ...press(keysym), up(mod)], { hint });
/** Ctrl + lowercase letter (keysym = code point, unshifted — test-enforced). */
export const ctrlChar = (id: string, label: string, c: string, hint?: string): KeyDef =>
  chord(id, label, XK.Control_L, c.charCodeAt(0), hint);

// ---- shared rows ----------------------------------------------------------
// Repeat set is EXACTLY arrows / ⌫ / Space (Delete is deliberately non-repeat
// and appears in no row).

// Exported so the shared QWERTY action row (qwertyLayout.ts) reuses the EXACT
// same defs — same keysyms, same repeat semantics, and same latch ids so a Ctrl
// latched on the QWERTY action row lights (and one-shot-wraps) identically to
// the per-OS profiles' Ctrl. Exporting them adds NOTHING to PROFILES, so the
// profile invariants (keyboardProfiles.test.ts iterates Object.values(PROFILES))
// are untouched.
export const ARROWS: KeyRow = [
  tap('up', '↑', XK.Up, { repeat: true }),
  tap('down', '↓', XK.Down, { repeat: true }),
  tap('left', '←', XK.Left, { repeat: true }),
  tap('right', '→', XK.Right, { repeat: true }),
];

// Ctrl+Alt+Del. THE ONLY WAY TO SEND IT — the stream toolbar's button is gone,
// so this key is the whole affordance, which is why it rides a BASE row (never
// moreRows, which landscape hides) in every profile that has one to put it on:
// it joins the shared MODS row below, plus the head of the dos F-key row. That
// covers every PC-style guest. The home-computer profiles (c64, appleii,
// atarist, amiga, android) and plan9 build their own rows and get none — those
// keyboards have no such combination to send. Single-tap: on DOS this reboots
// the guest.
export const CAD = macro(
  'cad', 'Ctrl-Alt-Del',
  [dn(XK.Control_L), dn(XK.Alt_L), ...press(XK.Delete), up(XK.Alt_L), up(XK.Control_L)],
  { hint: 'Ctrl+Alt+Del' },
);

export const NAV: KeyRow = [
  tap('esc', 'Esc', XK.Escape),
  tap('tab', 'Tab', XK.Tab),
  tap('bksp', '⌫', XK.BackSpace, { repeat: true }),
  tap('ret', '⏎', XK.Return),
  tap('space', 'Space', 0x20, { repeat: true, wide: true }),
  ...ARROWS,
];

export const CTRL_LATCH = latch('ctrl', 'Ctrl', XK.Control_L);
export const ALT_LATCH = latch('alt', 'Alt', XK.Alt_L);

// … and onto the modifier row, where it reads as what it is and — unlike the
// tail of the NAV row — needs no horizontal scroll to reach on a phone.
export const MODS: KeyRow = [latch('shift', 'Shift', XK.Shift_L), CTRL_LATCH, ALT_LATCH, CAD];

// ---- the Xerox Level-V function block -------------------------------------
// ViewPoint/Star are unusable without it: on a real Xerox keyboard the verbs of
// the interface are KEYS, not menu items, and `Tab` is not NEXT — the logon
// sheet cannot even be completed without NEXT.
//
// ONE family, a PER-MACHINE keycode map. The same logical buttons carry the
// same labels for the visitor, but the two Xerox machines in the lineup expose
// them through completely different host keys — Dwarf/Draco (the 6085) uses
// Ctrl+letter, while Darkstar (the 8010 Star) uses plain PC function keys. A
// single fixed key set would be silently dead on one of the two, so a machine
// contributes a BINDING table and the rows are built from it. A logical key the
// machine has no binding for is simply absent: a dead button is worse than a
// missing one.
type LevelVKey =
  | 'next' | 'open' | 'props' | 'move' | 'copy' | 'same'
  | 'again' | 'find' | 'undo' | 'help' | 'stop' | 'delete'
  | 'skip' | 'defaults' | 'expand';

const LEVEL_V_META: Record<LevelVKey, { label: string; hint: string }> = {
  next: { label: 'NEXT', hint: 'NEXT: move to the next field. The logon sheet asks for this key by name' },
  open: { label: 'OPEN', hint: 'OPEN the selected icon or document' },
  props: { label: 'PROPS', hint: 'PROPERTIES: the property sheet for the selection' },
  move: { label: 'MOVE', hint: 'MOVE the selection, then indicate where' },
  copy: { label: 'COPY', hint: 'COPY the selection, then indicate where' },
  same: { label: 'SAME', hint: 'SAME: give the selection the properties of the next thing you point at' },
  again: { label: 'AGAIN', hint: 'AGAIN: repeat the last action' },
  find: { label: 'FIND', hint: 'FIND' },
  undo: { label: 'UNDO', hint: 'UNDO the last action' },
  help: { label: 'HELP', hint: 'HELP' },
  stop: { label: 'STOP', hint: 'STOP the operation in progress' },
  delete: { label: 'DELETE', hint: 'DELETE the selection' },
  skip: { label: 'SKIP', hint: 'SKIP to the next field without filling this one' },
  defaults: { label: 'DEFAULTS', hint: 'DEFAULTS: restore this sheet to its default values' },
  expand: { label: 'EXPAND', hint: 'EXPAND / DEFN: expand the abbreviation at the caret' },
};

/** How one machine emits one Level-V key. */
type LevelVEmit = (id: string, label: string, hint: string) => KeyDef;
type LevelVBinding = Partial<Record<LevelVKey, LevelVEmit>>;

export const levelVRow = (bind: LevelVBinding, keys: readonly LevelVKey[]): KeyRow =>
  keys.flatMap((k) => {
    const emit = bind[k];
    return emit ? [emit(`lv-${k}`, LEVEL_V_META[k].label, LEVEL_V_META[k].hint)] : [];
  });

/** Level-V verb bound to Ctrl + a letter — Dwarf's documented `Ctrl!<letter>`. */
const lvCtrl = (c: string): LevelVEmit => (id, label, hint) => ctrlChar(id, label, c, hint);
/** Level-V verb bound to a bare key. */
const lvTap = (keysym: number): LevelVEmit => (id, label, hint) => tap(id, label, keysym, { hint });

// Dwarf/Draco (Xerox 6085 "Daybreak"). Ctrl is Dwarf's `xeroxControlKeyCode`,
// and these letters are exactly the rows this station's own keyboard map declares
// (scripts/build-guests/tiles/daybreak.sh writes kbd_linux_en_US.map). SKIP,
// DEFAULTS and EXPAND are deliberately unbound: Dwarf's map has no Ctrl binding
// for them, so a button would be dead.
export const DWARF_LEVEL_V: LevelVBinding = {
  next: lvCtrl('n'), open: lvCtrl('o'), props: lvCtrl('p'), move: lvCtrl('m'),
  copy: lvCtrl('c'), same: lvCtrl('s'), again: lvCtrl('a'), find: lvCtrl('f'),
  undo: lvCtrl('u'), help: lvCtrl('h'),
  stop: lvTap(XK.Escape), delete: lvTap(XK.Delete),
};

// Darkstar (Xerox 8010 "Dandelion"). The SAME Level-V verbs as the 6085, but
// the 8010 emits them as PLAIN keys, not as a Ctrl layer: Darkstar's README
// §3.2 maps the Star keyboard onto the PC function block and the navigation
// cluster. Verified on the live station — `Home` is the NEXT that wakes the
// logged-off machine and walks the Logon Option Sheet, and `F7` is the OPEN
// that opens the Directory icon. Three keys Dwarf cannot bind (SKIP, DEFAULTS,
// EXPAND) do exist here, so the Star's rows are longer than Daybreak's; that
// is `levelVRow` doing its job, not a discrepancy to reconcile.
export const STAR_LEVEL_V: LevelVBinding = {
  next: lvTap(XK.Home), open: lvTap(F(7)), props: lvTap(F(8)), move: lvTap(F(6)),
  copy: lvTap(F(4)), same: lvTap(F(5)), again: lvTap(F(1)), find: lvTap(F(3)),
  undo: lvTap(XK.Prior), help: lvTap(XK.Up),
  stop: lvTap(XK.Next), delete: lvTap(F(2)),
  // No `skip`: on the Star SKIP and NEXT are ONE key (Darkstar's table reads
  // "Skip/Next  Home"), so a second button would send the same keysym.
  defaults: lvTap(XK.Num_Lock), expand: lvTap(XK.End),
};

/**
 * The ViewPoint text-property keys. These are real keys on the 6085 keyboard's
 * top row and the only way to style text in the VP Document Editor; Dwarf maps
 * them onto F2..F11 (F1 and F12 are deliberately left free upstream).
 */
export const VP_TEXT_PROPERTIES: KeyRow = [
  tap('vp-bold', 'BOLD', F(3)), tap('vp-italic', 'ITALIC', F(4)),
  tap('vp-underline', 'UNDERLINE', F(7)), tap('vp-center', 'CENTER', F(2)),
  tap('vp-case', 'CASE', F(5)), tap('vp-strikeout', 'STRIKEOUT', F(6)),
  tap('vp-supersub', 'SUPER/SUB', F(8)), tap('vp-smaller', 'SMALLER', F(9)),
  tap('vp-margins', 'MARGINS', F(10)), tap('vp-font', 'FONT', F(11)),
];

export const ALT_TAB = chord('alt-tab', 'Alt+Tab', XK.Alt_L, XK.Tab, 'Switch task');
export const ALT_F4 = chord('alt-f4', 'Alt+F4', XK.Alt_L, F(4), 'Close window');
export const ctrlEsc = (hint: string): KeyDef => chord('ctrl-esc', 'Ctrl+Esc', XK.Control_L, XK.Escape, hint);

// ---- the profiles ---------------------------------------------------------

// PROFILES: split out to keyboardProfiles.data.ts (ts-src 600-line hard cap).

// Every production streamhost station, EXPLICITLY (test-enforced vs the registry).
export const OS_FAMILY: Record<string, Family> = {
  // cpm22: the Kaypro II's keyboard (dumped via mame-keymap.py) is a plain
  // ASCII typewriter layout — arrows, Ctrl, Caps Lock, a numeric keypad —
  // with nothing a PC keyboard lacks, so no dedicated family is needed.
  cpm22: 'generic',
  helenos: 'pc', serenityos: 'pc', sculpt: 'pc', toaruos: 'pc', kolibrios: 'pc',
  tinycore: 'pc', redstar2: 'pc',
  debian22: 'pc', // Debian 2.2 potato: GNOME 1.0 on XFree86 3.3.6 — X11 generic, no OS-level chord set
  redstar3: 'pc', postmarketos: 'generic',
  sailfishos: 'generic', templeos: 'pc', qnx: 'pc', haiku: 'pc',
  // palmos: a PalmPilot has no keyboard: its seven buttons are on the device
  // drawing (deviceRegistry.ts), and text is Graffiti.
  palmos: 'generic',
  datarover: 'pc', // AT keyboard on the Magic Bus; Alt is its Option button
  // hpm477: a printer has no keyboard. Its panel is touch plus three keys
  // (Back, Home, Help), all driven from the device drawing over the hardware
  // plane; deviceRegistry.ts keys the drawing on the station id, not on this
  // family, so 'generic' only satisfies the every-tile coverage rule.
  hpm477: 'generic',
  beos: 'pc',
  bebox: 'pc', // the same system in an early release, on a PC keyboard
  chokanji: 'pc', // 超漢字 / B-right/V (BTRON3) — menu-driven, Japanese-IME desktop; no PC chord set to profile
  newsos: 'generic', // NEWS-OS 4.1R: sxdm login + twm/xterm — no shell chord set to profile
  openvms: 'generic',
  vaxstation: 'generic', // VMS 5.5 with DECwindows: DCL in a DECterm, no chord set to profile
  ubuntu: 'pc', // Ubuntu 4.10 live CD, GNOME 2.8 — Alt+F2 Run dialog; no shell chord set to profile
  alpine: 'linux-tty',
  // Minix 2.0.4: an 80x25 console at a root ash prompt with no pointer and no X.
  // The linux-tty rows are exactly the vocabulary a visitor needs to walk /usr/src
  // — ^C, ^D, ^Z and the pipe/dash/slash characters — and Minix's own tty driver
  // implements all three signals. No Minix-specific chord set exists to profile.
  minix2: 'linux-tty',
  // linux012 (Linux 0.12, QEMU text console) is the same shape as minix2 above:
  // a bare kernel tty with no GUI, where everything a visitor does is typed. The
  // linux-tty rows carry the ^C/^D/^Z signals its tty driver implements and the
  // pipe/slash/dash characters the shell needs.
  linux012: 'linux-tty',
  // MIT ITS: a PDP-10 timesharing system behind a single terminal line. It
  // gets its own family because the linux-tty rows would be wrong twice over —
  // ^Z on ITS is how you LOG IN, not how you suspend a job, and the key ITS
  // documentation calls altmode is the one a visitor needs most after it.
  its: 'its',
  // 4.3BSD on a VAX-11/780: one xterm on a DZ11 tty line, no pointer and no X.
  // NOT linux-tty — that profile hides ^C/^D/^Z behind "More", and on a station
  // whose entire vocabulary is control characters they have to be on the face
  // of the keyboard. The row is built from the guest's own `stty everything`.
  vax43bsd: 'bsd-tty',
  // MVS 3.8j on a 3279 through x3270. A BLOCK-MODE terminal: the AID keys —
  // Enter, Clear, PA1..PA3, PF1..PF24 — are the whole interface, and Reset is
  // the only way out of the X SYSTEM keyboard lock. None of them are on a
  // modern keyboard, so nothing generic would do. The host half of the
  // mapping is the committed x3270 keymap in stations/mvs38/nspawn-inner.sh.
  mvs38: 'tn3270',
  // Multics MR12.8 on a DPS-8/M: one xterm on an FNP line, no pointer and no X.
  // NOT bsd-tty — Multics' erase and kill are the printable characters `#` and
  // `@` rather than ^? and ^U, its pathname separator is `>` rather than `/`,
  // and ^C suspends into a new command level instead of cancelling. A visitor
  // given the BSD row would have no working way to correct a typo.
  multics: 'multics',
  craystation: 'cray', crayconsole: 'cray', // words, commas and Enter; + and - page
  cdc6600: 'cray', // a period and Enter end every command of the Chippewa Operating System
  pdp1: 'generic', // Spacewar! and three more tapes: letters and digits; the keys stand on the paper guide
  pdp7: 'generic', // Unix of 1969 on a Teletype: no control characters; the card on the screen has the keys
  besm6: 'generic', // a terminal: letters, Enter, and Tab for Russian or Latin
  suse64: 'pc', // KDE 1.1.2 with a konsole open — the generic Unix rows are what a visitor types into
  win95: 'windows', palmpc: 'windows', win98se: 'windows', win2000: 'windows', proliant380: 'windows', win2008: 'windows', winxp: 'windows', reactos: 'windows',
  magiccap: 'windows', // Magic Cap for Windows (build 327) runs inside a win98se-class guest shell
  nt4: 'windows', // Explorer shell — Win95-era shortcuts apply
  win11: 'windows', // Same Explorer shortcut family; Fluent chrome, not new chords
  w2kalpha: 'windows-es40', // W2K RC2 on Alpha — the same NT 5.0 Explorer shell as win2000
  v120: 'suncde', // Solaris 9 with CDE
  blade1000: 'suncde', // Solaris 8 with CDE
  ultra40: 'generic', // the same desktop as ultra45
  ultra45: 'generic', // Solaris 10 with GNOME (Java Desktop System), not CDE
  ultra80: 'suncde', // Solaris 7 with CDE
  voyager: 'suncde', // Solaris 2.6 with CDE
  drsnx: 'generic', // DRS/NX 7: the UNIX Desktop, not CDE
  ataritt: 'generic', // Atari System V: Motif and xterm; TOS and its Help and Undo are not running
  hp370: 'generic', // Windows/9000: a root shell, no chord set to profile
  c3700: 'suncde', // HP-UX 11i v2 with CDE
  p5550q: 'suncde', // AIX 5.3 with CDE
  hpuxvue: 'suncde', // HP VUE — the Motif desktop CDE was built from; the CDE chord set (F1 Help, edit chords) is VUE's too
  aix432: 'suncde', // AIX 4.3.3 runs CDE itself — the same Motif chord set VUE gave it
  sunos414: 'generic', // OpenWindows/OPEN LOOK, not CDE — cut/copy/paste are the Sun
  //                     L-group keys, so the suncde Ctrl-chords would be wrong here
  aux: 'classicmac', // A/UX runs the Finder as its shell — Command chords, as macos753
  rhapsody: 'generic', // Platinum Finder over NeXT Workspace — install phase; revisit once the desktop is up
  tru64: 'suncde', // CDE desktop — the same CDE chord set the Solaris profile carries
  perq: 'generic', // POS G.7 is a character shell on a 1983 Three Rivers PERQ — no
  //                   modifier-chord vocabulary of its own, and the Kriz tablet
  //                   carries what a modern chord would: plain keys only
  lisa: 'classicmac', // Lisa Office System 3.1 — the Apple key chords the Macintosh inherited
  macos753: 'classicmac', // System 7.5.3 — Command chords are the only keyboard verbs it has
  macos9: 'classicmac', // Mac OS 9.2.2 — same Finder, same Command chords, five years on
  g3aio: 'classicmac', // Mac OS 8.1 on the school G3: the same Finder and Command chords
  // Mac OS X 10.3 Panther on the same Power Mac G4 as macos9. The kernel changed
  // completely; the keyboard verbs did not — ⌘N/⌘O/⌘W/⌘Q/⌘A are still the Finder's,
  // which is exactly the continuity Apple was selling, so classicmac is right here
  // rather than a new family.
  macosx: 'classicmac',
  g5: 'classicmac',
  xserve: 'classicmac',
  xserve2008: 'classicmac',
  copland: 'classicmac',
  g4cube: 'classicmac',
  // macsys1 gets its OWN family, not classicmac: the Macintosh 512K's M0110
  // keyboard has NO arrow keys (they arrive on the M0110A in 1986), no Esc, no
  // Ctrl and no function keys, so classicmac's base row would put five dead
  // buttons on a 1984 exhibit. System 1.0 has no command line either, so the
  // Command chords are the whole keyboard vocabulary — and Undo/Cut/Copy/Paste
  // on ⌘Z/⌘X/⌘C/⌘V are the ones this machine introduced to the world.
  macsys1: 'classicmac128',
  // ravynOS 0.6.1. Command chords are the project's stated design goal, but the
  // classicmac family would be wrong here on both counts: its rows are Finder
  // verbs (⌘O open, ⌘N new folder, ⌘. cancel) and the 0.6.x build ships no file
  // manager and no browser, so they would be buttons with nothing to act on;
  // and the one Command chord that certainly works, ⌘⇧Q, quits the WindowServer
  // and takes the desktop away with no Filer left to restart it. What a visitor
  // can actually use is Terminal.app over a FreeBSD 15 userland with zsh, which
  // is what the generic Unix rows are for. Revisit if the Filer ever ships.
  ravynos: 'pc',
  // Olo (a 2026 Rust/Wayland desktop on Fedora 45) ships its Mac keyboard
  // profile: ⌘ is the Super key and Control does the window work (⌃↑ overview,
  // ⌃1..⌃9 workspaces), so it needs both on the base row — its own family.
  olo: 'olo',
  win311: 'win3x', nt351: 'win3x', // NT 3.51 runs the Program Manager shell
  amstradcpc: 'generic',
  mpf2: 'generic', // BASIC prompt only; no shell chords to profile
  // MSX2 (Philips NMS 8250): MSX-BASIC/MSX-DOS 2 prompt, an otherwise
  // ordinary PC-ish key layout (the GRAPH/CODE/KANA/dead keys are cosmetic,
  // not chords a visitor needs) — no dedicated profile until a real MSX
  // keyboard matrix quirk shows up on the framebuffer.
  msx2: 'generic', svi328: 'generic', svi328cpm: 'generic', svi728: 'generic', svi738: 'generic',
  symbos: 'generic',
  msxturbor: 'generic', // Japanese MSX matrix; right Alt maps the guest Kana key.
  freedos: 'dos', msdoswin1: 'dos',
  // SCO Xenix 386 2.3.4: a System V text console, so the linux-tty rows' job
  // exactly (^C/^D/^Z on a PC-101 board) — plus the one thing that IS the
  // exhibit, Multiscreen: Alt+F1..Alt+F4 switch between four independent
  // console sessions. Those are chords, not taps, so they get their own row
  // rather than relying on a visitor latching Alt before an F-key.
  xenix: 'xenix',
  // bootOS: a bare `$` prompt over BIOS int 16h; the dos rows lead with
  // Ctrl+Alt+Del, which is the way home from a boot-sector game.
  bootos: 'dos',
  // PC/GEOS: a full GUI over DOS, but its chords are its own (Ctrl+Esc for the
  // Express menu, F1 help) rather than Windows 3.x's, so the dos rows' Ctrl+Alt+Del
  // stays the honest common ground until a GEOS profile is worth writing.
  pcgeos: 'dos',
  // ETH Native Oberon 2.3.6. Oberon has no chords at all: its verbs are mouse
  // clicks and interclicks on command words, and the keyboard only ever feeds
  // text to the caret. The generic rows are the honest floor until there is
  // something Oberon-specific worth a profile.
  oberon: 'generic',
  // Visi On: a graphical desktop over PC-DOS 2.00, but it takes over the machine
  // almost completely and its own commands live on the mouse-driven strip along
  // the bottom (HELP CLOSE OPEN FULL FRAME OPTIONS TRANSFER STOP), not on chords.
  // The dos rows' Ctrl+Alt+Del is the honest common ground, as with pcgeos.
  vision: 'dos-xt',
  openbsd: 'pc', // fvwm/xterm: plain X11 desktop, no OS-specific chord set
  // Red Hat Linux 6.2: GNOME 1.0 under Enlightenment on XFree86 3.3.6, a US
  // PC keyboard. No GNOME-1-specific chord set worth a profile; the generic
  // Unix rows are the honest common ground, at the fleet's pacing floor.
  redhat62: 'pc',
  // PC-BSD 1.5.1 is KDE 3.5 on X.org: a standard PC-104 board, Alt+F1 for the
  // K menu, Alt+F2 run, Ctrl+Esc the process table. No dedicated KDE profile yet;
  // 'generic' is the honest PC-104 common ground.
  pcbsd: 'pc',
  // NetBSD 1.4.1 under XFree86 3.3.3.1 / ctwm: an xterm, so the generic Unix rows.
  netbsd14: 'pc',
  // FreeBSD 4.11 under KDE 3.3.2: a full 101-key PC board driving XFree86, but
  // KDE 3's chords (Alt+F2 run, Ctrl+Esc process table) are its own, so it takes
  // the generic Unix rows like netbsd14 until a KDE profile is worth writing.
  freebsd411: 'pc',
  os2warp: 'os2',
  // OS/2 1.3 Presentation Manager: the same OS/2 chord set as Warp — a plain
  // 101-key PC board, Ctrl+Esc for the task list, Alt+Esc to cycle windows.
  os213: 'os2',
  ps2m80: 'os2',
  solaris: 'suncde',
  // IRIX 6.5 under 4Dwm. Motif-derived like CDE, but the suncde profile's rows
  // are CDE's own (Help on F1, the CDE edit chords) rather than Indigo Magic's,
  // so it takes the generic Unix rows until an IRIX profile is worth writing.
  irix: 'generic',
  indyr4400: 'generic',
  fuel: 'generic', // the same IRIX desktop on the Fuel
  onyx2: 'generic', // the same IRIX desktop on the Onyx2
  octane: 'generic', // the same IRIX desktop on the Octane
  indigo2: 'generic', // IRIX 4 on the Indigo2
  o2: 'generic', // the same IRIX desktop on the O2
  symbolics: 'generic', // Genera on the Symbolics XL1200: its own keys are F1 to F12
  ninefront: 'plan9',
  // Slackware 3.4: fvwm95 over XFree86 with xterm/bash — a PC keyboard driving
  // a Unix shell, so the generic Unix rows apply.
  slackware: 'pc',
  // Apollo DN3500, Domain/OS SR10.4.1: the Display Manager's own keys (CMD,
  // READ, EXIT …) are not on a PC keyboard. The shifted number row is carried
  // by keyboards.ts charMap.
  domainos: 'apollo',
  // Fujitsu FM TOWNS, Towns OS V2.1 L51: TownsMENU is a mouse-driven icon
  // desktop over a JIS keyboard (SH_KEY_MAP handles the JIS punctuation
  // shift table in keyboards.ts) — no TownsMENU-specific chord set has been
  // built yet (the pointer is OPEN, docs/lab/FMTOWNS-WAVE.md), so generic.
  fmtowns: 'generic',
  android: 'android',
  c64: 'c64',
  // The same C64, stopped at BASIC instead of GEOS: same keyboard, same VICE
  // bindings (RUN/STOP is Esc, RESTORE is PageUp, C= is Tab).
  c64basic: 'c64',
  plus4: 'plus4',
  // Same keyboard as the c64 (Commodore reused the VIC-20's), and the same VICE
  // bindings drive it: RUN/STOP is Esc, RESTORE is PageUp, C= is Tab.
  vic20: 'c64',
  // Same keyboard again, plus a CP/M button — the Z80 is what this station is for.
  c128: 'c128',
  // The two PETs take DIFFERENT families on purpose: VICE picks the keymap from
  // each model's kbd_type, and the 1977 chiclet machine and the 1980 business
  // machine genuinely have different keys. Neither can take the c64 family —
  // the Commodore key and RESTORE are both C64-era additions, so two of that
  // row's buttons would be dead. See docs/guests/pet2001.md and cbm8032.md.
  pet2001: 'pet',
  cbm8032: 'petbusiness',
  // CBM 610: a BASIC prompt and nothing else. Unlike the c64/plus4 machines this
  // keyboard has no key a PC lacks — there is no Commodore key on a CBM-II and
  // its numeric pad is ordinary digits — so the generic rows already cover it.
  cbm2: 'generic',
  // 2.11BSD on a DL11 console: a plain 7-bit tty with no window system and no
  // chords beyond the line-editing keys the machine prints itself (erase, ^U,
  // ^C, ^D), which the generic Unix rows already carry.
  pdp11: 'generic',
  // Three DEC keyboard monitors (RT-11 KMON, MCR, DCL). F5, F6 and F7 put their
  // disk packs in the drive.
  decos: 'generic',
  // NOT a keyboard exhibit at all: the GT40's Lunar Lander reads the VT11 LIGHT
  // PEN and nothing else, so there is no layout to profile. This row exists to
  // satisfy the coverage test; the on-screen keyboard sends nothing the guest
  // will act on.
  gt40: 'generic',
  // Xerox Alto: its own family, because the exhibit's whole interaction is four
  // Executive commands and there is nothing generic about them.
  alto: 'alto',
  // Sinclair ZX81. Its keyboard is genuinely unlike a PC's, but the hard part
  // is not a mapping problem: at the `K` cursor the machine is in KEYWORD mode,
  // so one keypress enters a whole BASIC word (P gives PRINT). What a visitor
  // cannot find are the SHIFT chords — RUBOUT, EDIT, BREAK, the cursor keys —
  // which is exactly what the zx81 profile above puts on screen.
  zx81: 'zx81',
  // Dragon 32: BASIC only, but BREAK and CLEAR are real keys with no PC label,
  // so it takes its own two-button family rather than the generic rows.
  dragon32: 'dragon',
  trs80m3: 'trs80m3',
  // Oric Atmos: a BASIC prompt and nothing else, and no key a PC keyboard
  // lacks — MAME maps the host's keys onto the Oric matrix by position, and the
  // Atmos layout is ASCII-shaped. Its two extra keys (FUNCT and the Oric's own
  // CTRL) do nothing at the READY prompt, so the generic rows already cover it.
  oricatmos: 'generic',
  // The only German keyboard in the lineup, and the only machine whose plain
  // letter row is upper case. Both need their own profile.
  kc854: 'kc854',
  // The QL's own keys, and three SuperBASIC one-liners: the machine's idle
  // screen is completely mute, so the buttons are the only invitation.
  sinclairql: 'sinclairql',
  // NeXTSTEP takes the generic Unix rows. The Workspace's own chords hang off
  // the NeXT Command key, which Previous maps to Alt and which the generic rows
  // already expose; the machine's real interface is the mouse, and a bespoke
  // profile would only duplicate what the on-screen menus already show.
  nextstep: 'generic',
  // medley: maiko maps X keysyms straight onto the Lisp keyboard; a plain
  // US layout over XTEST is what the Interlisp project itself runs on Linux.
  medley: 'generic',
  // BBC Micro Model B: ESCAPE, the BREAK key MAME hides on host F12, and the
  // machine's ten RED function keys, which MAME drives from F1..F10 offset by
  // one (host F1 is the BBC's f0). None of the three is findable by guessing.
  bbcmicro: 'bbcmicro',
  // ARM Evaluation System: the same BBC host keyboard, but the exhibit is the
  // ARM supervisor rather than BASIC, so the rows are its four commands.
  armeval: 'armeval',
  apple2: 'appleii',
  // apple2e is the same //e keyboard on MAME's apple2ee: Open/Closed Apple ride
  // on the Alt keysyms the ctlsock keymap binds to the driver's Apple keys.
  apple2e: 'appleii',
  // apple2gs is an ADB machine running a Finder, so it does NOT take the
  // 8-bit `appleii` rows — see the applegs block in
  // keyboardProfiles.data.exotic.ts for why Open Apple changes job here.
  apple2gs: 'applegs',
  // riscos3 (Acorn Archimedes, MAME aa310) is a mouse-driven desktop like
  // nextstep/medley above: the Filer and its apps live on Select/Menu/Adjust
  // clicks, and the generic rows cover the plain US-ish Acorn layout MAME's
  // aa310 keyboard MCU exposes for typing into a window.
  riscos3: 'generic',
  atarist: 'atarist',
  amiga: 'amiga', aros: 'amiga', amigaos35: 'amiga', a1000: 'amiga', a3000: 'amiga',
  // amix runs System V on Amiga hardware, so it keeps the Amiga keyboard
  // (the profile already carries Ctrl, which the Unix shell needs).
  amix: 'amiga',
  // The ZX Spectrum needs a profile of its own and could not borrow one: its
  // 40-key matrix has no punctuation, no cursor keys and no Ctrl, and its two
  // shifts do different jobs from a PC's.
  zxspectrum: 'zxspectrum',
  // The SAM Coupé runs Spectrum software but does NOT take the Spectrum's
  // profile — see the samcoupe block in keyboardProfiles.data.exotic.ts for
  // why a full keyboard with the wrong labels needs its own family.
  samcoupe: 'samcoupe',
  // Atari 800XL. NOT the atarist family (a different machine, a different
  // matrix) and not generic: the arrow keys on this station are the joystick,
  // and the menu's cursor keys are CTRL chords on punctuation. See the
  // atari800xl block in keyboardProfiles.data.exotic.ts.
  atari800xl: 'atari800xl',
  // Xerox 6085 under Dwarf/Draco. The only profile in this file whose base rows
  // are entirely machine-specific verbs; see the Level-V block above for why it
  // is built from a per-machine binding table rather than a fixed key set.
  daybreak: 'xerox-dwarf',
  star: 'xerox-star',
  // Nokia 9300 Communicator: four command buttons beside the screen and eight
  // application buttons below it, none of them on a PC keyboard — its own
  // family in keyboardProfiles.data.handheld.ts.
  nokia9300: 'nokia9300',
};

// keyboardProfileFor lives in keyboardProfiles.data.ts alongside PROFILES: it
// needs PROFILES, and this module must stay free of any runtime import back
// from the data module — data.ts needs these row builders already
// initialized at its own module-eval time, which a two-way import cannot
// guarantee (a genuine value-level import cycle, confirmed by a TDZ failure
// when this was tried). Import keyboardProfileFor from
// './keyboardProfiles.data', not from here.
