// StreamView keyboard-lock + key-forwarding predicates.
// Extracted verbatim from StreamView.tsx (pure module helpers — no React state).

import { DEVICE_KEY_INPUT_CLASS } from '../../device/deviceTypes';

type KeyboardLockApi = { lock?: (keys?: string[]) => Promise<void>; unlock?: () => void };
export const keyboardLockApi = (): KeyboardLockApi | undefined =>
  (navigator as unknown as { keyboard?: KeyboardLockApi }).keyboard;

// GFN cinema model — FULL System Keyboard Lock. GeForce NOW's fullscreen handler
// (webrtc-streaming-client.js `Ig(true)`, ~L16638) calls navigator.keyboard.lock()
// with a large CURATED key list that already includes ArrowLeft/ArrowRight. We go
// one step further and call lock() with NO ARGUMENT: that captures EVERY key the
// OS/browser would otherwise swallow (Ctrl/Cmd+Arrow = macOS Mission Control /
// move-space, F11, Cmd+W, PrintScreen, …) and delivers it to the page so we can
// forward it to the guest AND preventDefault the system action. The no-arg form is
// a strict superset of GFN's list and needs no per-combo maintenance.
//   Escape is a deliberate exception the UA enforces even under a full lock: a
// SHORT Escape keydown is still delivered to us (→ guest), while press-and-HOLD
// Escape exits fullscreen. That IS our hold-to-exit-cinema gesture, so the existing
// Escape timer/exit path keeps working unchanged.
//   lock() only actually intercepts system keys while the document is fullscreen,
// and is a graceful no-op when the API is absent (Safari/Firefox — JS-level
// keydown capture + preventDefault remains the baseline there).
export function lockAllSystemKeys(): void { lockSystemKeys(); }
/** Only these keys, by their codes; without any, all of them. */
export function lockSystemKeys(codes?: string[]): void {
  if (!window.isSecureContext) return;
  const kb = keyboardLockApi();
  if (!kb?.lock) return;
  try { kb.lock(codes)?.catch(() => { /* rejected — JS-level capture still applies */ }); }
  catch { /* unsupported */ }
}
export function unlockSystemKeys(): void {
  if (!window.isSecureContext) return;
  try { keyboardLockApi()?.unlock?.(); } catch { /* not supported */ }
}

// preventDefault policy — GFN's `lb()` predicate (webrtc-streaming-client.js L17082)
// preventDefaults essentially every key it forwards while streaming, so the OS/
// browser never also acts on it. We split by fullscreen:
//   WINDOWED: leave the browser's own shortcuts (Ctrl/Cmd/Alt combos, F5/F11/F12)
//     alone so the user keeps every escape hatch (System Keyboard Lock isn't active
//     outside fullscreen anyway, so there's nothing to gain by grabbing them).
//   FULLSCREEN cinema (System Keyboard Lock active): we OWN the keyboard. Prevent
//     the system default for EVERY forwarded key, INCLUDING modifier+arrow combos —
//     this is the whole fix: on macOS Ctrl+ArrowRight / Cmd+ArrowRight are Mission
//     Control "move a space" and get swallowed before the guest (DOOM) sees them.
//     Keyboard Lock delivers the key; this preventDefault kills the residual OS/
//     browser action. Cmd+W/Cmd+Q/Cmd+Tab aren't page-preventable, so this can't
//     trap the user; F11/F12 stay usable as a manual break-out.
export function needsPreventDefault(e: KeyboardEvent, fs: boolean): boolean {
  if (e.key === 'F11' || e.key === 'F12') return false;
  if (!fs) {
    if (e.ctrlKey || e.metaKey || e.altKey) return false;
    if (e.key === 'F5') return false;
    return true;
  }
  return true;
}

// The GeForce-NOW-style stats toggle: Cmd+N (mac) / Ctrl+N (win/linux), no other
// modifiers. Reliable in fullscreen where keyboard.lock hands us the key.
export function isDebugToggle(e: KeyboardEvent): boolean {
  if (!(e.metaKey || e.ctrlKey)) return false;
  if (e.altKey || e.shiftKey) return false;
  return e.code === 'KeyN' || e.key === 'n' || e.key === 'N';
}

// ---------------------------------------------------------------------------
// Form-field vs. device-key-control predicates (M4 boundary).
//
// A REAL typing field (the OSK's "type here → guest" input, a URL/text
// toolbar box, contenteditable) owns every key while focused — the guest
// never sees it, this element does. A device-drawing key's own
// `<input class="dev-key-input">` (KeyCap.tsx) is NOT one of these: it is an
// accessible ACTIVATION control (Tab-focusable, Enter/Space = press), not a
// text field, so it must not swallow the rest of the keyboard the way a real
// typing field does — that was M4's bug (Esc, and everything else, dead
// while the OSK's own text field had focus), and treating a drawn key's
// control the same way reproduced the identical shape on the device page.
export function isTypingField(t: EventTarget | null): boolean {
  const el = t as HTMLElement | null;
  if (!el) return false;
  // A modal that owns the keyboard while it is open (the hpm477 sheet viewer),
  // or page controls that do (a device drawing's view switcher and service
  // page): whatever control inside has focus, even one styled as a drawn key.
  if (el.closest?.('[data-key-owner]')) return true;
  if (el.classList?.contains(DEVICE_KEY_INPUT_CLASS)) return false;
  return el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.isContentEditable;
}

// A drawn key's OWN activation keys. KeyCap's onKeyDown/onKeyUp already turn
// these into a press/release of the KEY'S real keysym via deviceSender —
// forwarding the literal 'Enter'/' ' keysym here too would double-send.
// Every other physical key (Esc, arrows, F-keys, Tab, letters+Shift…) still
// forwards normally so physical typing keeps working no matter which drawn
// key last took focus.
export function isDeviceKeyActivation(t: EventTarget | null, key: string): boolean {
  return (key === 'Enter' || key === ' ') && ownsActivation(t);
}

// Page controls laid over a live guest (the print notice, ui/print) carry this
// attribute to get the same deal as a drawn key: Enter/Space/Tab act on the
// control, every other key still reaches the guest.
export const LOCAL_KEYS_ATTR = 'data-local-keys';

function ownsActivation(t: EventTarget | null): boolean {
  const el = t as HTMLElement | null;
  return !!el && (!!el.classList?.contains(DEVICE_KEY_INPUT_CLASS) || !!el.hasAttribute?.(LOCAL_KEYS_ATTR));
}

// Tab's default action (move focus to the next drawn key) must survive
// alongside forwarding it to the guest, or Tab order breaks the moment
// physical Tab also drives the guest — so the forwarder skips ONLY the
// preventDefault for Tab while a drawn key control has focus, never the
// forward itself.
export function isDeviceKeyTabNav(t: EventTarget | null, key: string): boolean {
  return key === 'Tab' && ownsActivation(t);
}

// A mouse or a finger leaves the focus on what it pressed: the button would then keep
// the Enter, Space and Tab meant for the guest, and a slider every key. So a click gives
// them back. Whoever came to a control with the keyboard keeps it (their click has no
// `detail`), and so does what is typed into, a list of choices, and a dialog.
const PRESSED_INPUTS = ['button', 'submit', 'reset', 'checkbox', 'radio', 'range'];

export function givesKeysBack(el: Element | null): boolean {
  if (!el || el.closest('[role="dialog"]') || (el as HTMLElement).isContentEditable) return false;
  if (el.tagName === 'INPUT') return PRESSED_INPUTS.includes((el as HTMLInputElement).type);
  return el.tagName !== 'TEXTAREA' && el.tagName !== 'SELECT';
}

/** For as long as `signal` lasts. In the capture phase, before the click opens something that takes the focus itself. */
export function giveKeysBackAfterClicks(signal: AbortSignal): void {
  window.addEventListener('click', (event) => {
    const focused = document.activeElement as HTMLElement | null;
    if (event.detail > 0 && focused !== document.body && givesKeysBack(focused)) focused?.blur();
  }, { capture: true, signal });
}
