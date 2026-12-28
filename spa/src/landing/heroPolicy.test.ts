import { describe, expect, it } from 'vitest';
import {
  GRACE_WARN_SECONDS,
  HIDDEN_GRACE_MS,
  IDLE_GRACE_MS,
  MEANINGFUL_EVENTS,
  UNENGAGED_GRACE_MS,
  budgetRunning,
  graceSecondsLeft,
  heroBlockedLine,
  heroPlayable,
  isMeaningful,
  mirroredRemaining,
  releaseDue,
  shouldAutoClaim,
  type AutoClaimFacts,
  type HoldFacts,
} from './heroPolicy';

// The rules that decide whether one of twenty-four cells is spent on somebody
// who is not there, and — since the operator reported both as one bug — when a
// stranger's intro time starts. Every case below is either a way the landing
// page quietly holds a machine for a crawler, or a way it quietly spends a
// visitor's minute on a headline they were still reading.

const T0 = 1_700_000_000_000;
const hold = (over: Partial<HoldFacts> = {}): HoldFacts => ({
  now: T0,
  claimedAt: T0,
  engagedAt: null,
  lastPresenceAt: null,
  hiddenSince: null,
  ...over,
});

describe('MEANINGFUL_EVENTS', () => {
  // The operator's own line: "the 1 minute should only start after I have
  // interacted with the machine in a meaningful way like first click or
  // keyboard entry. just moving the mouse over the display canvas should not
  // start it." This is that sentence, as a list.
  it('counts a press, a tap and a key', () => {
    expect(isMeaningful('pointerdown')).toBe(true);
    expect(isMeaningful('mousedown')).toBe(true);
    expect(isMeaningful('touchstart')).toBe(true);
    expect(isMeaningful('keydown')).toBe(true);
  });

  it('does NOT count a mouse merely crossing the machine', () => {
    for (const type of ['mousemove', 'pointermove', 'pointerover', 'mouseover', 'mouseenter']) {
      expect(isMeaningful(type)).toBe(false);
    }
  });

  it('does not count reading past it either', () => {
    // `wheel` was on this list once. Scrolling down to the collection below the
    // fold passes over the machine on the way, which would start a minute the
    // visitor never asked for.
    for (const type of ['wheel', 'scroll', 'focus', 'keyup', 'mouseup', 'pointerup']) {
      expect(isMeaningful(type)).toBe(false);
    }
  });

  it('is the whole list, so nothing is counted that is not written down', () => {
    expect([...MEANINGFUL_EVENTS]).toEqual(['pointerdown', 'mousedown', 'touchstart', 'keydown']);
  });
});

describe('budgetRunning', () => {
  it('does not run before the visitor has touched the machine', () => {
    expect(budgetRunning({ holding: true, engaged: false })).toBe(false);
  });

  it('runs once they have', () => {
    expect(budgetRunning({ holding: true, engaged: true })).toBe(true);
  });

  it('stops while they hold nothing, however engaged they are', () => {
    // Sixty seconds of CONNECTED time: between a release and the next claim
    // the visitor is spending nothing.
    expect(budgetRunning({ holding: false, engaged: true })).toBe(false);
  });
});

describe('releaseDue', () => {
  it('holds a fresh, visible, untouched cell inside the grace', () => {
    expect(releaseDue(hold({ now: T0 + UNENGAGED_GRACE_MS - 1 }))).toBeNull();
  });

  it('keeps a machine through a slow read of the whole page', () => {
    // THE REGRESSION. At fifteen seconds this returned 'never-driven' while
    // the visitor was still reading the lede, and the only way back re-rolled
    // the station — the two bugs the operator reported, in one line.
    expect(releaseDue(hold({ now: T0 + 45_000 }))).toBeNull();
  });

  it('does not count a mouse crossing the picture as being there', () => {
    // There is no `mousemove` fact in HoldFacts at all, and that is the point:
    // the only way to be engaged is an event from MEANINGFUL_EVENTS, so a
    // pointer wandering over the stage cannot postpone anything.
    expect(releaseDue(hold({ now: T0 + UNENGAGED_GRACE_MS }))).toBe('never-driven');
  });

  it('releases an un-engaged cell the moment the grace runs out', () => {
    expect(releaseDue(hold({ now: T0 + UNENGAGED_GRACE_MS }))).toBe('never-driven');
  });

  it('lets a press anywhere on the hero buy the whole window again', () => {
    // Pressing a switcher chip proves a person is here. It proves nothing about
    // the guest, so it is not engagement — but taking their machine away
    // ninety seconds after they chose it would be absurd.
    const pressed = { lastPresenceAt: T0 + 90_000 };
    expect(releaseDue(hold({ ...pressed, now: T0 + 90_000 + UNENGAGED_GRACE_MS - 1 }))).toBeNull();
    expect(releaseDue(hold({ ...pressed, now: T0 + 90_000 + UNENGAGED_GRACE_MS }))).toBe('never-driven');
  });

  it('releases a never-engaged cell IMMEDIATELY when the tab is hidden', () => {
    // The strongest signal there is: claimed and instantly backgrounded is a
    // crawler or a middle-click, and neither will ever look at the frame.
    expect(releaseDue(hold({ hiddenSince: T0, now: T0 + 1 }))).toBe('hidden');
  });

  it('keeps a visible cell for as long as the visitor drives it', () => {
    const now = T0 + 80 * 60_000;
    expect(releaseDue(hold({ engagedAt: T0, lastPresenceAt: now - IDLE_GRACE_MS + 1, now }))).toBeNull();
  });

  it('releases a driven cell that nobody has touched for the idle window', () => {
    const driven = { engagedAt: T0, lastPresenceAt: T0 + 60_000 };
    expect(releaseDue(hold({ ...driven, now: T0 + 60_000 + IDLE_GRACE_MS }))).toBe('idle');
  });

  it('gives an engaged cell the longer grace when the tab goes hidden', () => {
    const driven = { engagedAt: T0 + 1_000, hiddenSince: T0 + 2_000 };
    expect(releaseDue(hold({ ...driven, now: T0 + 2_000 + HIDDEN_GRACE_MS - 1 }))).toBeNull();
    expect(releaseDue(hold({ ...driven, now: T0 + 2_000 + HIDDEN_GRACE_MS }))).toBe('hidden');
  });

  it('gives a hidden, never-engaged cell no benefit of the doubt at all', () => {
    expect(releaseDue(hold({ hiddenSince: T0, now: T0 }))).toBe('hidden');
  });
});

describe('graceSecondsLeft', () => {
  it('counts down from the grace and never goes negative', () => {
    const base = { claimedAt: T0, lastPresenceAt: null };
    expect(graceSecondsLeft({ ...base, now: T0 })).toBe(UNENGAGED_GRACE_MS / 1000);
    expect(graceSecondsLeft({ ...base, now: T0 + UNENGAGED_GRACE_MS - 800 })).toBe(1);
    expect(graceSecondsLeft({ ...base, now: T0 + 10 * UNENGAGED_GRACE_MS })).toBe(0);
  });

  it('restarts from the last press on the page', () => {
    expect(graceSecondsLeft({ claimedAt: T0, lastPresenceAt: T0 + 50_000, now: T0 + 50_000 }))
      .toBe(UNENGAGED_GRACE_MS / 1000);
  });

  it('warns late enough to be a warning', () => {
    // A caption that says "touch it or it goes back" for a hundred seconds is
    // furniture the visitor stops reading.
    expect(GRACE_WARN_SECONDS).toBeLessThan(UNENGAGED_GRACE_MS / 1000 / 2);
  });
});

describe('heroPlayable', () => {
  const caps = (over: Partial<Parameters<typeof heroPlayable>[0]> = {}) => ({
    wt: true, vd: true, rtc: true, secure: true, ...over,
  });

  it('plays on the primary path', () => {
    expect(heroPlayable(caps({ rtc: false }))).toBe(true);
  });

  it('plays on the WebRTC fallback with NEITHER primary API', () => {
    // The lesson in three/streamTransportSelect.ts, restated as a gate: Safari
    // has no WebTransport and Firefox-Android has no VideoDecoder, and both
    // play perfectly well. A hero that demanded both would poster them.
    expect(heroPlayable(caps({ wt: false, vd: false }))).toBe(true);
  });

  it('posters a browser with no path at all', () => {
    expect(heroPlayable(caps({ wt: false, vd: false, rtc: false }))).toBe(false);
    expect(heroPlayable(caps({ wt: true, vd: false, rtc: false }))).toBe(false);
  });

  it('posters an insecure context whatever it claims to support', () => {
    expect(heroPlayable(caps({ secure: false }))).toBe(false);
  });

  it('says what is missing without blaming the visitor', () => {
    expect(heroBlockedLine(caps({ secure: false }))).toMatch(/secure/i);
    expect(heroBlockedLine(caps({ wt: false, vd: false, rtc: false }))).toMatch(/current Safari/);
  });
});

describe('shouldAutoClaim', () => {
  const facts = (over: Partial<AutoClaimFacts> = {}): AutoClaimFacts => ({
    playable: true,
    visible: true,
    access: 'open',
    role: 'anon',
    budget: { budgetSeconds: 60, remainingSeconds: 60, expired: false },
    holding: false,
    busy: false,
    attempts: 0,
    ...over,
  });

  it('claims for a capable, visible stranger at an open door', () => {
    expect(shouldAutoClaim(facts())).toBe(true);
  });

  it('claims for a signed-in visitor, who has no budget block at all', () => {
    expect(shouldAutoClaim(facts({ role: 'viewer', budget: undefined }))).toBe(true);
  });

  it('does not claim into a background tab', () => {
    expect(shouldAutoClaim(facts({ visible: false }))).toBe(false);
  });

  it('does not claim for a browser that cannot render the picture', () => {
    expect(shouldAutoClaim(facts({ playable: false }))).toBe(false);
  });

  it('waits for the access answer instead of guessing', () => {
    expect(shouldAutoClaim(facts({ access: undefined }))).toBe(false);
  });

  it('respects a closed door, and an invited door for a stranger', () => {
    expect(shouldAutoClaim(facts({ access: 'closed' }))).toBe(false);
    expect(shouldAutoClaim(facts({ access: 'invited', role: 'anon' }))).toBe(false);
    expect(shouldAutoClaim(facts({ access: 'invited', role: 'viewer' }))).toBe(true);
  });

  it('does not claim once the anonymous budget is spent', () => {
    const spent = { budgetSeconds: 60, remainingSeconds: 0, expired: true };
    expect(shouldAutoClaim(facts({ budget: spent }))).toBe(false);
  });

  it('is a ONE-shot: never re-fires after an attempt', () => {
    // Everything after the first claim comes from a button a person pressed.
    expect(shouldAutoClaim(facts({ attempts: 1 }))).toBe(false);
  });

  it('never claims a second cell while one is held or in flight', () => {
    expect(shouldAutoClaim(facts({ holding: true }))).toBe(false);
    expect(shouldAutoClaim(facts({ busy: true }))).toBe(false);
  });
});

describe('mirroredRemaining', () => {
  it('mirrors the server number as wall time passes', () => {
    expect(mirroredRemaining(60, T0, T0)).toBe(60);
    expect(mirroredRemaining(60, T0, T0 + 12_400)).toBe(48);
  });

  it('SNAPS to a later poll instead of drifting away from it', () => {
    // The contract makes the server authoritative; a client that accumulated
    // its own ticks would disagree with the plane that enforces the budget.
    expect(mirroredRemaining(41, T0 + 20_000, T0 + 21_000)).toBe(40);
  });

  it('never shows a negative countdown', () => {
    expect(mirroredRemaining(3, T0, T0 + 90_000)).toBe(0);
  });

  it('ignores a clock that ran backwards between polls', () => {
    expect(mirroredRemaining(30, T0, T0 - 5_000)).toBe(30);
  });

  it('STANDS STILL while the visitor holds no machine', () => {
    // The budget is CONNECTED time. A disconnected visitor is spending
    // nothing, and a clock that ran anyway would sprint away from the
    // server between polls and jump back up on the next one.
    expect(mirroredRemaining(45, T0, T0 + 30_000, false)).toBe(45);
    expect(mirroredRemaining(45, T0, T0 + 30_000, true)).toBe(15);
  });

  it('still refuses to render a negative number when disconnected', () => {
    expect(mirroredRemaining(-4, T0, T0, false)).toBe(0);
  });
});
