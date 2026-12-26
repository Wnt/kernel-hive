// ============================================================================
//  keyboardProfiles.data.pc — PROFILES entries for the PC/Unix/Commodore
//  families, half of the per-machine PROFILES literal split out of
//  keyboardProfiles.ts (ts-src 600-line hard cap). See keyboardProfiles.ts
//  for the wire-rule notes that govern every keysym below, and
//  keyboardProfiles.data.ts for the other half and the assembled PROFILES.
// ============================================================================

import type { KeyboardProfile } from './keyTypes';
import { XK } from '../../three/useStreamControl';
import {
  tap, latch, macro, ch, dn, up, press, F, fkeyRow, CBM_C, RUNSTOP_RESTORE, chord, ctrlChar,
  ARROWS, CAD, NAV, MODS, CTRL_LATCH, ALT_TAB, ALT_F4, ctrlEsc, XF86_HOMEPAGE,
} from './keyboardProfiles';
import { EDIT_NAV, prtsc, SCRLK, PAUSE, BREAK, ALT_PRTSC, withoutPause } from './pcSpecialKeys';

export type PcFamily =
  | 'generic' | 'linux-tty' | 'windows' | 'win3x' | 'dos' | 'os2' | 'xenix'
  | 'suncde' | 'plan9' | 'android' | 'c64' | 'plus4' | 'c128'
  | 'pet' | 'petbusiness' | 'zx81' | 'dragon' | 'trs80m3' | 'its' | 'bsd-tty' | 'tn3270'
  | 'multics' | 'cray' | 'pc' | 'windows-es40' | 'dos-xt' | 'olo';

// Windows 95 onward. Print Screen copies the whole screen to the clipboard and
// Alt+PrtSc the active window — Paint's Edit → Paste shows either. The Win and
// Menu keys ride the base row: the Win key arrived with Windows 95.
const WINDOWS: KeyboardProfile = {
  family: 'windows',
  rows: [NAV, [...MODS, tap('win', 'Win', XK.Super_L, { hint: 'Windows key — the Start menu' }), tap('menu', 'Menu', XK.Menu, { hint: 'Menu key — the context menu' })]],
  moreRows: [
    [ALT_TAB, ALT_F4, ctrlEsc('Start menu'), ALT_PRTSC],
    [prtsc('Print Screen — copies the whole screen to the clipboard'), SCRLK, PAUSE, BREAK],
    EDIT_NAV,
    fkeyRow(1, 12),
  ],
};

// DOS on an AT-class machine. No Print Screen: DOS sends the screen to LPT1,
// and there is no printer to wait for. Pause holds a scrolling DIR; Ctrl+Break
// stops a batch file or a BASIC program.
const DOS: KeyboardProfile = {
  family: 'dos',
  // No modifier row in the base rows here, so C-A-D leads the F-key row (and
  // MODS in moreRows drops it, or the id would collide within the profile).
  rows: [NAV, [CAD, ...fkeyRow(1, 10)]],
  moreRows: [MODS.filter((d) => d.id !== 'cad'), EDIT_NAV, [...fkeyRow(11, 12), SCRLK, PAUSE, BREAK]],
};

export const PROFILES_PC: Record<PcFamily, KeyboardProfile> = {
  generic: { family: 'generic', rows: [NAV, MODS], moreRows: [fkeyRow(1, 12)] },

  // The generic rows on PC hardware (x86 Unix, BeOS/Haiku, the hobby OSes):
  // plus the edit cluster and Print Screen, which BeOS, Haiku, GNOME and KDE
  // bind to a screenshot. No Win key: these desktops do not give it a job.
  pc: {
    family: 'pc',
    rows: [NAV, MODS],
    moreRows: [[...EDIT_NAV, prtsc('Print Screen')], fkeyRow(1, 12)],
  },

  // Olo 2026.12.20 in its default Mac keyboard profile (the User's Guide,
  // "How to Use This Guide"): ⌘ is the Super/Windows key, sent as Super_L as
  // classicmac does. Unlike classicmac it keeps Ctrl, which Olo's workspace
  // and overview chords need. No C-A-D: the compositor gives it no job, and a
  // visitor has no reason to reach the Linux console behind it. ⌃⌘Q (lock the
  // screen) is deliberately not offered: it would leave the next visitor at a
  // password prompt.
  olo: {
    family: 'olo',
    rows: [NAV, [
      latch('cmd', '⌘', XK.Super_L, 'Command — the Super key in Olo\'s Mac profile'),
      latch('shift', 'Shift', XK.Shift_L), CTRL_LATCH, latch('opt', '⌥', XK.Alt_L, 'Option (Alt)'),
    ]],
    moreRows: [
      [
        chord('cmd-space', '⌘Space', XK.Super_L, 0x20, 'Command palette — type an app or a setting'),
        chord('cmd-tab', '⌘Tab', XK.Super_L, XK.Tab, 'Switch applications (Twitcher)'),
        chord('ctrl-up', '⌃↑', XK.Control_L, XK.Up, 'Overview of every window'),
        chord('cmd-n', '⌘N', XK.Super_L, 'n'.charCodeAt(0), 'New window'),
        chord('cmd-w', '⌘W', XK.Super_L, 'w'.charCodeAt(0), 'Close the window'),
      ],
      EDIT_NAV,
    ],
  },

  'linux-tty': {
    family: 'linux-tty',
    rows: [NAV, MODS],
    moreRows: [
      [
        ctrlChar('ctrl-c', '^C', 'c', 'Interrupt'),
        ctrlChar('ctrl-d', '^D', 'd', 'EOF / logout'),
        ctrlChar('ctrl-z', '^Z', 'z', 'Suspend'),
        ch('|'), ch('-'), ch('/'),
      ],
      EDIT_NAV,
      fkeyRow(1, 12),
    ],
  },

  // MIT ITS on a PDP-10, reached through one DZ11 terminal line. Its verbs are
  // control characters and the altmode, so they go in an ALWAYS-VISIBLE base
  // row rather than moreRows: ^Z is how a visitor logs in at all, and a key
  // that is one "More" tap away is a key a visitor never finds. Esc is the
  // altmode — the 1960s name for the key, and what ITS documentation calls it.
  //
  // Deliberately absent: ^\ escapes to the SIMH simulator prompt and ^] to the
  // telnet client. Both would take the visitor out of the exhibit and into the
  // plumbing, so neither is offered here; the on-screen keyboard is the whole
  // vocabulary of the station.
  its: {
    family: 'its',
    rows: [
      [
        ctrlChar('ctrl-z', '^Z', 'z', 'Log in to ITS'),
        tap('altmode', 'Altmode', XK.Escape, { hint: 'Esc — ITS calls it altmode' }),
        ctrlChar('ctrl-x', '^X', 'x', 'Emacs prefix'),
        ctrlChar('ctrl-c', '^C', 'c', 'Interrupt'),
        ctrlChar('ctrl-l', '^L', 'l', 'Redisplay'),
      ],
      MODS,
    ],
    moreRows: [NAV],
  },

  // 4.3BSD on a VAX-11/780, reached through one DZ11 terminal line. The
  // control characters are not a power-user extra here, they are the ONLY way
  // to do several ordinary things, so they sit in an ALWAYS-VISIBLE base row
  // rather than behind "More": a key one tap away is a key a visitor never
  // finds. MEASURED in the guest with `stty everything` (2026-09-20), not
  // assumed from Linux habits:
  //
  //   intr ^C · eof ^D · kill ^U · werase ^W · susp ^Z · quit ^\ · stop ^S/^Q
  //   erase ^? (DEL, not ^H — xterm runs with backarrowKey:false to match)
  //
  // ^D is the one that matters most: it is how a visitor LOGS OUT and hands
  // the station back, and 4.3BSD offers no `exit` from the login shell that a
  // 1986 visitor would have reached for first. Esc is here for vi, which is
  // the editor on this machine and has no menus.
  //
  // Deliberately absent: ^] would escape to the telnet client (the station
  // runs `telnet -E` so it cannot), and ^S/^Q flow control is a foot-gun that
  // freezes the terminal with no visible cause. ^\ is offered because SIGQUIT
  // is a real part of the 1986 vocabulary and it does not leave the exhibit.
  'bsd-tty': {
    family: 'bsd-tty',
    rows: [
      [
        ctrlChar('ctrl-c', '^C', 'c', 'Interrupt'),
        ctrlChar('ctrl-d', '^D', 'd', 'End of file — and how you log out'),
        ctrlChar('ctrl-u', '^U', 'u', 'Kill the whole line'),
        ctrlChar('ctrl-z', '^Z', 'z', 'Suspend the job'),
        tap('esc', 'Esc', XK.Escape, { hint: 'vi command mode' }),
      ],
      MODS,
    ],
    // NAV minus its own Esc, which is promoted to the base row above; the ids
    // have to stay unique across the whole profile.
    moreRows: [
      [
        tap('tab', 'Tab', XK.Tab),
        tap('bksp', '⌫', XK.BackSpace, { repeat: true }),
        tap('ret', '⏎', XK.Return),
        tap('space', 'Space', 0x20, { repeat: true, wide: true }),
        ...ARROWS,
      ],
      [
        ctrlChar('ctrl-w', '^W', 'w', 'Erase the last word'),
        ctrlChar('ctrl-r', '^R', 'r', 'Reprint the line'),
        ctrlChar('ctrl-l', '^L', 'l', 'Redisplay (vi)'),
        ctrlChar('ctrl-bslash', '^\\', '\\', 'Quit — SIGQUIT'),
        ch('|'), ch('~'), ch('/'),
      ],
    ],
  },

  // IBM MVS 3.8j on a 3279 colour display, reached through x3270. A 3270 is NOT
  // a glass teletype: it is a BLOCK-MODE terminal. Nothing a visitor types
  // leaves the terminal until an ATTENTION IDENTIFIER key is pressed, and the
  // AID keys ARE the interface — Enter, Clear, PA1..PA3 and PF1..PF24 are how
  // you do everything on this machine. None of them exist on a modern
  // keyboard, so a profile that only offered letters would leave a visitor
  // typing into a screen that never answers.
  //
  // RESET is the key that saves the exhibit. A 3270 locks its keyboard and
  // shows X SYSTEM / X-f the moment you type into a protected field or while
  // the host is thinking, and until the keyboard is reset NOTHING a visitor
  // does has any effect — the single most common way for a 3270 newcomer to
  // conclude the machine is broken. It rides a base row for that reason.
  //
  // PF3 (End/Exit) and PF1 (Help) are on the base row because they are the
  // only way out of an ISPF panel, and PF7/PF8 because a mainframe scrolls
  // with function keys, never with the arrow keys — the arrows move the CURSOR
  // inside the form and are in moreRows where they belong.
  //
  // THE HOST SIDE OF THIS TABLE IS COMMITTED, NOT INHERITED: every mapping
  // below is written into the station's own x3270 keymap in
  // streamhost/stations/mvs38/nspawn-inner.sh, so the two ends are one
  // contract. The keysyms are chosen from what guestQuirks.keysymToScancode
  // can actually resolve — XK_Pause, the key a desktop tn3270 client would use
  // for Clear, was NOT in that table when this keymap was cut, so Clear rides
  // Alt+C; the x3270 keymap is the contract now, and Alt+C stays.
  tn3270: {
    family: 'tn3270',
    rows: [
      [
        tap('enter', 'Enter', XK.Return, { hint: 'Send the screen to the host' }),
        chord('clear', 'Clear', XK.Alt_L, 0x63, 'Clear the screen'),
        tap('reset', 'Reset', XK.Escape, { hint: 'Unlock the keyboard after X SYSTEM' }),
        chord('pa1', 'PA1', XK.Alt_L, 0x31, 'Program Attention 1 — the TSO interrupt'),
        tap('eraseeof', 'Erase EOF', XK.End, { hint: 'Erase to the end of the field' }),
        tap('tab', 'Tab', XK.Tab, { hint: 'Next input field' }),
        chord('backtab', '⇤', XK.Shift_L, XK.Tab, 'Previous input field'),
      ],
      [
        tap('pf1', 'PF1', F(1), { hint: 'Help' }),
        tap('pf3', 'PF3', F(3), { hint: 'End / Exit' }),
        tap('pf7', 'PF7', F(7), { hint: 'Scroll up' }),
        tap('pf8', 'PF8', F(8), { hint: 'Scroll down' }),
        tap('pf10', 'PF10', F(10), { hint: 'Scroll left' }),
        tap('pf11', 'PF11', F(11), { hint: 'Scroll right' }),
        tap('pf12', 'PF12', F(12), { hint: 'Retrieve the last command' }),
      ],
    ],
    moreRows: [
      [
        tap('pf2', 'PF2', F(2)), tap('pf4', 'PF4', F(4)), tap('pf5', 'PF5', F(5)),
        tap('pf6', 'PF6', F(6)), tap('pf9', 'PF9', F(9)),
        chord('pa2', 'PA2', XK.Alt_L, 0x32), chord('pa3', 'PA3', XK.Alt_L, 0x33),
      ],
      [
        // PF13..PF24 are Shift+PF1..PF12 on a real 3279 keyboard too.
        chord('pf13', 'PF13', XK.Shift_L, F(1)), chord('pf14', 'PF14', XK.Shift_L, F(2)),
        chord('pf15', 'PF15', XK.Shift_L, F(3)), chord('pf16', 'PF16', XK.Shift_L, F(4)),
        chord('pf17', 'PF17', XK.Shift_L, F(5)), chord('pf18', 'PF18', XK.Shift_L, F(6)),
      ],
      [
        chord('attn', 'Attn', XK.Alt_L, 0x61, 'Attention'),
        chord('sysreq', 'SysReq', XK.Alt_L, 0x73, 'System Request'),
        chord('eraseinput', 'Erase Inp', XK.Alt_L, 0x65, 'Erase every input field'),
        chord('dup', 'Dup', XK.Alt_L, 0x64, 'Duplicate'),
        chord('fieldmark', 'FldMrk', XK.Alt_L, 0x6d, 'Field Mark'),
        tap('insert', 'Ins', XK.Insert, { hint: 'Insert mode on/off' }),
        tap('del', 'Del', XK.Delete),
      ],
      [
        tap('home', 'Home', XK.Home, { hint: 'First input field' }),
        tap('bksp', '⌫', XK.BackSpace, { repeat: true }),
        tap('space', 'Space', 0x20, { repeat: true, wide: true }),
        ...ARROWS,
      ],
    ],
  },

  // Multics MR12.8 on a DPS-8/M, reached through one FNP terminal line.
  //
  // Multics predates every convention a PC keyboard is built around, so this
  // profile is NOT bsd-tty with a different name. Every key below was proven
  // on this station's own framebuffer 2026-09-20; nothing unverified is here,
  // because a dead key is silent through the whole pipeline.
  //
  //   #  ERASE one character. Proven: `prinq#t_wd` reached Multics as
  //      `print_wd`. Backspace does NOT erase on a Multics tty, so this key is
  //      the only way a visitor can correct a typo, and it is a PRINTABLE
  //      character rather than a control code.
  //   @  KILL the whole line. Proven: `this is rubbish@date_time` ran
  //      `date_time` alone.
  //   ^C QUIT. Proven at a `More help?` prompt: Multics printed QUIT and the
  //      prompt became `r 05:09 1.707 422 level 2`. Note what that means — on
  //      Multics an interrupt does not cancel the program, it SUSPENDS it and
  //      hands you a new command level. `release` throws that level away.
  //   >  <  Multics pathnames are `>user_dir_dir>SysAdmin>Repair`. `>` is the
  //      separator and `<` means the parent directory; there is no `/` here.
  //
  // Deliberately absent: ^D (not an end-of-file on a Multics tty — `logout` is
  // how you leave, and it is in the type-in demo), ^S/^Q flow control (freezes
  // the terminal with no visible cause), and any telnet escape (the station's
  // bridge offers none, so there is nothing to fall out of the exhibit into).
  multics: {
    family: 'multics',
    rows: [
      [
        ch('#'),
        ch('@'),
        ctrlChar('ctrl-c', '^C', 'c', 'QUIT — suspends, and gives you a new command level'),
        ch('>'),
        ch('<'),
      ],
      MODS,
    ],
    moreRows: [
      [
        tap('tab', 'Tab', XK.Tab),
        tap('ret', '⏎', XK.Return),
        tap('space', 'Space', 0x20, { repeat: true, wide: true }),
        tap('esc', 'Esc', XK.Escape),
        ...ARROWS,
      ],
      [ch('*'), ch('='), ch('"'), ch('-'), ch('_'), ch('.'), ch('$')],
    ],
  },
  // The operator's terminals of the Cray X-MP. A command is words with commas,
  // + and - turn the pages of a display, and the / commands belong to interactive COS.
  cray: {
    family: 'cray',
    rows: [
      [
        tap('ret', '⏎', XK.Return),
        ch(','),
        ch('+'),
        ch('-'),
        ch('/'),
        ch('.'),
      ],
      MODS,
    ],
    moreRows: [
      [tap('space', 'Space', 0x20, { repeat: true, wide: true }), ch('='), ch('_'), ch('$'), ch('*')],
    ],
  },

  // SCO Xenix 386 2.3.4 — the linux-tty rows (this is the System V console the
  // Linux one was modelled on) plus Multiscreen, the feature the exhibit is
  // here to show: Alt+F1..Alt+F4 are four independent login sessions on one
  // console. Four screens because the station's golden runs four getties.
  xenix: {
    family: 'xenix',
    rows: [NAV, MODS],
    moreRows: [
      [
        chord('alt-f1', 'Alt+F1', XK.Alt_L, F(1), 'Multiscreen 1'),
        chord('alt-f2', 'Alt+F2', XK.Alt_L, F(2), 'Multiscreen 2'),
        chord('alt-f3', 'Alt+F3', XK.Alt_L, F(3), 'Multiscreen 3'),
        chord('alt-f4', 'Alt+F4', XK.Alt_L, F(4), 'Multiscreen 4'),
      ],
      [
        ctrlChar('ctrl-c', '^C', 'c', 'Interrupt'),
        ctrlChar('ctrl-d', '^D', 'd', 'EOF / logout'),
        ctrlChar('ctrl-z', '^Z', 'z', 'Suspend'),
        ch('|'), ch('-'), ch('/'),
      ],
      EDIT_NAV,
      fkeyRow(1, 12),
    ],
  },

  windows: WINDOWS,
  // w2kalpha: es40's ctlsock has no Pause key, so no Pause and no Break.
  'windows-es40': withoutPause(WINDOWS, 'windows-es40'),

  // Windows 3.x — no Win/Menu key existed; Ctrl+Esc opens the Task List. Print
  // Screen and Alt+PrtSc copy to the Clipboard exactly as they do on Win95.
  win3x: {
    family: 'win3x',
    rows: [NAV, MODS],
    moreRows: [
      [ctrlEsc('Task List'), ALT_TAB, ALT_F4, ALT_PRTSC],
      [prtsc('Print Screen — copies the whole screen to the Clipboard'), SCRLK, PAUSE, BREAK],
      EDIT_NAV,
      fkeyRow(1, 12),
    ],
  },

  dos: DOS,
  // vision (Visi On, 1983): the PC/XT's 83-key keyboard had no Pause key, and
  // the x11test path PCE reads has no Pause row either.
  'dos-xt': withoutPause(DOS, 'dos-xt'),

  os2: {
    family: 'os2',
    rows: [NAV, MODS],
    moreRows: [
      // Alt+F10 is the CUA MAXIMIZE shortcut (Alt+F4 close … Alt+F9 minimize,
      // Alt+F10 maximize) — label it as what it does. The system menu is
      // Alt+Space; ship it only after a live-station verification pass.
      [ctrlEsc('Window List'), ALT_F4, chord('alt-f10', 'Maximize', XK.Alt_L, F(10), 'Alt+F10 — maximize window')],
      // No Print Screen: OS/2 sends it to the printer, and there is none.
      [SCRLK, PAUSE, BREAK],
      EDIT_NAV,
      fkeyRow(1, 12),
    ],
  },

  // v1: verified-safe CDE equivalents; flips to the real Sun L-group after T2.
  suncde: {
    family: 'suncde',
    rows: [NAV, MODS],
    moreRows: [
      [
        tap('help', 'Help', F(1), { hint: 'CDE Help (F1)' }),
        ctrlChar('copy', 'Copy', 'c'),
        ctrlChar('cut', 'Cut', 'x'),
        ctrlChar('paste', 'Paste', 'v'),
        ctrlChar('undo', 'Undo', 'z'),
      ],
      fkeyRow(1, 12),
    ],
  },

  // rio is mouse-chord driven; chord buttons are pointer-domain, out of scope.
  plan9: { family: 'plan9', rows: [NAV] },

  android: {
    family: 'android',
    rows: [
      [
        tap('back', 'Back', XK.Escape, { hint: 'Back (Esc)' }),
        tap('home', 'Home', XF86_HOMEPAGE, { hint: 'Home — go to launcher' }),
        tap('menu', 'Menu', XK.Menu),
        tap('bksp', '⌫', XK.BackSpace, { repeat: true }),
        tap('ret', '⏎', XK.Return),
      ],
      ARROWS,
    ],
  },

  c64: {
    family: 'c64',
    rows: [[
      tap('runstop', 'RUN/STOP', XK.Escape, { hint: 'RUN/STOP (VICE: Esc)' }),
      macro('warmstart', 'STOP+RESTORE', RUNSTOP_RESTORE,
        { hint: 'RUN/STOP held, then RESTORE — clears the screen and brings BASIC back' }),
      tap('cbm', 'C=', XK.Tab, { hint: 'Commodore key (VICE: Tab)' }),
      latch('ctrl', 'Ctrl', XK.Control_L),
      tap('ret', '⏎', XK.Return),
      ...ARROWS,
    ]],
    moreRows: [fkeyRow(1, 8)],
  },

  // Plus/4: the c64 row plus the thing this machine is actually FOR — its four
  // applications in ROM. THE ORDER OF THESE BUTTONS IS THE ORDER A VISITOR USES
  // THEM. The station rests on the machine's power-on screen, which prints
  // "3-PLUS-1 ON KEY F1", so the first button does exactly that; the next three
  // switch module once the suite is up.
  //
  // Each of those three has to open the suite's command prompt first, and that
  // needs the Commodore key — which does not exist on a Mac, a PC or a phone
  // (it is Tab under VICE's symbolic keymap, which nobody would guess). So the
  // whole documented sequence rides in one macro: C= + C, then "to Word" / "to
  // Calculator" / "to File manager", then RETURN. The sequences are the ones
  // scripts/build-guests/tiles/plus4.sh proves against the live guest on every build.
  plus4: {
    family: 'plus4',
    rows: [[
      macro('suite', '3-PLUS-1', [...press(F(1)), ...press(XK.Return)],
        { hint: 'F1 then RETURN — what the power-on screen tells you to press' }),
      macro('to-word', 'Word', [...CBM_C, ...press(0x74), ...press(0x77), ...press(XK.Return)],
        { hint: 'C= C then tw — the ROM word processor' }),
      macro('to-calc', 'Calc', [...CBM_C, ...press(0x74), ...press(0x63), ...press(XK.Return)],
        { hint: 'C= C then tc — the ROM spreadsheet' }),
      macro('to-file', 'File', [...CBM_C, ...press(0x74), ...press(0x66), ...press(XK.Return)],
        { hint: 'C= C then tf — the ROM file manager' }),
      tap('ret', '⏎', XK.Return),
      ...ARROWS,
    ]],
    moreRows: [[
      tap('cbm', 'C=', XK.Tab, { hint: 'Commodore key (VICE: Tab)' }),
      tap('runstop', 'RUN/STOP', XK.End, { hint: 'RUN/STOP — stops a running program (VICE: End)' }),
      tap('esc', 'ESC', XK.Escape, { hint: 'The Plus/4’s own ESC key' }),
      latch('ctrl', 'Ctrl', XK.Control_L),
    ], fkeyRow(1, 8)],
  },

  // C128: the c64 keys (Commodore reused the keyboard) plus the one thing no
  // other station in the lineup can do. The scene is the machine's untouched
  // 80-column BASIC 7.0 power-on screen with the CP/M 3.0 system disk already
  // in drive 8, so its second CPU is exactly one BASIC keyword away — but only
  // if you know the keyword, which is why it is a button. The load is slow
  // (CP/M Plus comes in through an emulated 1541) and the screen narrates it,
  // so the hint says so rather than letting it read as a hang.
  //
  // THERE IS DELIBERATELY NO C64 BUTTON. GO64 works and freezes the picture:
  // C64 mode paints the VIC-II while the visible canvas is the VDC. Measured
  // 2026-08-09 — two byte-identical frames 10 s apart, against a control pair
  // that differs as the cursor blinks — and re-measured by
  // scripts/build-guests/tiles/c128.sh on every build.
  c128: {
    family: 'c128',
    rows: [[
      macro('boot-cpm', 'CP/M',
        [...press(0x62), ...press(0x6f), ...press(0x6f), ...press(0x74), ...press(XK.Return)],
        { hint: 'BOOT — starts CP/M 3.0 on the Z80; the load takes about a minute' }),
      tap('runstop', 'RUN/STOP', XK.Escape, { hint: 'RUN/STOP (VICE: Esc)' }),
      tap('cbm', 'C=', XK.Tab, { hint: 'Commodore key (VICE: Tab)' }),
      latch('ctrl', 'Ctrl', XK.Control_L),
      tap('ret', '⏎', XK.Return),
      ...ARROWS,
    ]],
    // HELP and 40/80 DISPLAY are absent on purpose: neither has a verified
    // end-to-end scancode path on this station yet, and a dead key is silent
    // through the whole pipeline.
    moreRows: [[
      macro('warmstart', 'STOP+RESTORE', RUNSTOP_RESTORE,
        { hint: 'RUN/STOP held, then RESTORE — clears the screen and brings BASIC back' }),
    ], fkeyRow(1, 8)],
  },

  // PET 2001 — the 1977 chiclet machine. NOT the c64 profile: no Commodore key,
  // no RESTORE, no function keys. RUN/STOP is the key that matters, because the
  // exhibit's type-in demo is an infinite loop and without it a visitor who runs
  // the demo can only get back to READY. by resetting the station. Verified on the
  // live station: Esc gave "BREAK IN 30 / READY.".
  //
  // Backspace is DELIBERATELY ABSENT: it does not reach the PET's INST/DEL under
  // VICE's graphics-keyboard symbolic keymap ("PRINT 1234" survived two presses
  // unchanged), and a dead key is silent through the whole pipeline.
  pet: {
    family: 'pet',
    rows: [[
      tap('runstop', 'RUN/STOP', XK.Escape,
        { hint: 'RUN/STOP — stops a running program (VICE: Esc)' }),
      tap('ret', '⏎', XK.Return),
      ...ARROWS,
    ]],
  },

  // CBM 8032 — the business PET, and a SEPARATE family from the 2001 above even
  // though both are PETs. VICE selects its keymap from the model's kbd_type, and
  // -model 8032 is KBD_TYPE_BUSINESS_UK: a different physical keyboard with keys
  // the chiclet machine does not have. These five are read from that keymap
  // (sdl_buuk_sym.vkm in the guest's own /usr/local/share/vice/PET/). No F-key
  // row: the business keyboard has no function keys, and the keymap spends host
  // F1/F2 on the machine's own ESC and RVS OFF instead.
  petbusiness: {
    family: 'petbusiness',
    rows: [[
      tap('runstop', 'RUN/STOP', XK.Escape, { hint: 'RUN/STOP (VICE: Esc)' }),
      tap('pet-esc', 'ESC', F(1), { hint: "the business keyboard's own ESC (VICE: F1)" }),
      tap('clrhome', 'CLR/HOME', XK.Home, { hint: 'CLR/HOME (VICE: Home)' }),
      tap('rvsoff', 'RVS OFF', XK.Prior, { hint: 'Reverse off (VICE: PageUp)' }),
      tap('rpt', 'RPT', XK.Next, { hint: 'RPT — key repeat (VICE: PageDown)' }),
      tap('ret', '⏎', XK.Return),
      ...ARROWS,
    ]],
  },

  // Sinclair ZX81. The ZX81's 40-key membrane has no Esc, no Backspace, no
  // cursor keys and no punctuation of its own: everything beyond the letters
  // and the one-key BASIC keywords is SHIFT plus another key, and the words are
  // printed above the keys rather than anywhere a modern visitor would look.
  // MAME passes host SHIFT straight through to the emulated SHIFT, so each of
  // these is an honest chord and not a gallery invention.
  //
  // EVERY ROW HERE WAS PROVED ON THE LIVE FRAMEBUFFER (clone of the station,
  // 2026-08-09): RUBOUT deleted the whole PRINT token and the cursor returned
  // to `K`; FUNCTION changed the cursor glyph from `K` to `F`; BREAK visibly
  // changed the screen at rest. NEWLINE is proved by the builder's own
  // keyboard proof.
  //
  // WHAT IS DELIBERATELY ABSENT, and why: the ZX81's cursor keys (SHIFT+5/6/7/8)
  // and EDIT (SHIFT+1). Not because they are believed broken — because they
  // could not be POSITIVELY verified. The ZX81 draws its cursor as an inverse
  // block sitting BETWEEN characters, so moving it left shifts the rest of the
  // line right by one cell and leaves the frame's total ink identical; the
  // framebuffer proof could not tell "moved" from "ignored", and a key that
  // might be dead does not go on the exhibit. Plain arrow keys are absent for
  // a different and firmer reason: the ZX81 has no such keys at all, so they
  // would be four buttons that cannot work.
  zx81: {
    family: 'zx81',
    rows: [[
      latch('shift', 'SHIFT', XK.Shift_L, 'SHIFT — the red symbol on each key'),
      tap('newline', 'NEWLINE', XK.Return, { hint: 'NEWLINE — the ZX81 has no Enter key' }),
      macro('rubout', 'RUBOUT', [dn(XK.Shift_L), ...press(0x30), up(XK.Shift_L)],
        { hint: 'SHIFT+0 — the only way to delete; a keyword goes whole' }),
      macro('zx-function', 'FUNCTION', [dn(XK.Shift_L), ...press(XK.Return), up(XK.Shift_L)],
        { hint: 'SHIFT+NEWLINE — then a key gives the word printed BELOW it' }),
      macro('break', 'BREAK', [dn(XK.Shift_L), ...press(0x20), up(XK.Shift_L)],
        { hint: 'SHIFT+SPACE — stops a running program' }),
    ]],
  },

  // Dragon 32. Microsoft Extended Color BASIC and nothing else, so there is no
  // shell to profile — but the machine has two keys a PC keyboard does not
  // label, and both are things a visitor will want. BREAK stops a running
  // program (the Dragon's equivalent of Ctrl+C) and CLEAR wipes the screen;
  // MAME's dragon32 matrix binds them to Esc and Home, which is what these two
  // buttons send. The arrows are the Dragon's own cursor keys.
  dragon: {
    family: 'dragon',
    rows: [[
      tap('break', 'Break', XK.Escape, { hint: 'BREAK — stops a running BASIC program' }),
      tap('clear', 'Clear', XK.Home, { hint: 'CLEAR — clears the screen' }),
      tap('ret', '⏎', XK.Return),
      ...ARROWS,
    ]],
  },
  // The TRS-80 Model III is the same with its orange reset button, which brings the menu back.
  trs80m3: {
    family: 'trs80m3',
    rows: [[
      tap('break', 'Break', XK.Escape, { hint: 'BREAK — stops a running BASIC program' }),
      tap('clear', 'Clear', XK.Home, { hint: 'CLEAR — clears the screen' }),
      tap('ret', '⏎', XK.Return),
      tap('reset', 'Reset', F(10), { hint: 'The orange reset button — back to the menu' }),
      ...ARROWS,
    ]],
  },

};
