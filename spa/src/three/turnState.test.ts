import { describe, expect, it } from 'vitest';
import { blocks, FREE, nextAskMs, readTurn, taken, timeLeft, turnStation, turnWords, type TurnState } from './turnState';

describe('turnState', () => {
  it('knows a machine that somebody else is at, with turns and without', () => {
    expect(taken(FREE)).toBe(false);
    expect(taken(readTurn({ state: 'free', others: 1 }))).toBe(true);
    expect(taken({ state: 'playing', secondsLeft: 60, waiting: 0 })).toBe(false);
    expect(taken({ state: 'waiting', place: 1, waiting: 1, atMostSeconds: 60 })).toBe(true);
  });

  it('has turns at a station, and none at a visitor’s own copy', () => {
    expect(turnStation('/signal/win95.json')).toBe('win95');
    expect(turnStation('/walkin/signal/abc.json')).toBeNull();
    expect(turnStation('https://labhost/signal/win95.json')).toBeNull();
  });

  it('takes an answer it cannot read for no answer', () => {
    for (const doc of [null, 'x', {}, { state: 'dancing' }, { state: 'playing' }, { state: 'waiting', place: 1 }, { state: 'constructor' }]) {
      expect(readTurn(doc)).toEqual(FREE);
    }
    const playing = { state: 'playing', secondsLeft: 5, waiting: 0 };
    expect(readTurn(playing)).toEqual(playing);
  });

  it('keeps the visitor out in every state but a free machine and one’s own turn', () => {
    expect(blocks(FREE)).toBe(false);
    expect(blocks({ state: 'playing', secondsLeft: 1, waiting: 0 })).toBe(false);
    expect(blocks({ state: 'ready', secondsLeft: 1 })).toBe(true);
    for (const state of ['resting', 'invited', 'nobody'] as const) {
      expect(blocks({ state })).toBe(true);
      expect(readTurn({ state })).toEqual({ state });
      expect(turnWords({ state }, 'Lisa')?.title).toContain('Lisa');
    }
  });

  it('asks again when the time runs out, and otherwise every beat', () => {
    expect(nextAskMs(FREE)).toBe(15000);
    expect(nextAskMs({ state: 'playing', secondsLeft: 3600, waiting: 0 })).toBe(15000);
    expect(nextAskMs({ state: 'playing', secondsLeft: 3, waiting: 0 })).toBe(3700);
  });

  it('offers a button exactly where the server waits for a press', () => {
    const button = (turn: TurnState) => turnWords(turn, 'Lisa')?.button;
    expect(button({ state: 'ready', secondsLeft: 9 })).toBe('Start');
    expect(turnWords({ state: 'ready', secondsLeft: 1 }, 'Lisa')?.text).toBe('Lisa is free for you for 1 more second.');
    expect(button({ state: 'ready', secondsLeft: 0 })).toBe('Wait in line again');
    expect(button({ state: 'over', reason: 'ended', waiting: 0, inUse: false })).toBe('Go on');
    expect(button({ state: 'over', reason: 'ended', waiting: 2, inUse: true })).toBe('Wait in line again');
    expect(button({ state: 'over', reason: 'missed', waiting: 0, inUse: true })).toBe('Wait in line again');
    expect(button({ state: 'waiting', place: 2, waiting: 3, atMostSeconds: 90 })).toBeUndefined();
    expect(button({ state: 'resting' })).toBeUndefined();
    expect(turnWords(FREE, 'Lisa')).toBeNull();
  });

  it('tells the time left near the end, or when others wait', () => {
    expect(timeLeft({ state: 'playing', secondsLeft: 3000, waiting: 0 })).toBeNull();
    expect(timeLeft({ state: 'playing', secondsLeft: 3000, waiting: 1 })).toBe('50 minutes left, 1 person is waiting');
    expect(timeLeft({ state: 'playing', secondsLeft: 42, waiting: 0 })).toBe('1 minute left');
  });
});
