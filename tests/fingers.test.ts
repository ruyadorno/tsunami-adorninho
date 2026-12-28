import { describe, expect, it } from 'vitest';
import { Fingers } from '../src/input/fingers';
import { Intents } from '../src/input/intents';

const pad = (): { i: Intents; f: Fingers } => {
  const i = new Intents();
  return { i, f: new Fingers(i, 'touch') };
};

describe('fingers on the buttons', () => {
  it('presses, slides to the next button and lifts', () => {
    const { i, f } = pad();
    f.at(1, 'jump');
    expect(i.takePress('jump')).toBe(true);
    f.at(1, 'left');
    expect([i.isDown('jump'), i.isDown('left')]).toEqual([false, true]);
    f.at(1, undefined);
    expect(i.isDown('left')).toBe(false);
    f.at(1, 'left');
    f.lift(1);
    expect(i.isDown('left')).toBe(false);
  });

  it('holds three buttons with three fingers', () => {
    const { i, f } = pad();
    f.sync([[1, 'jump'], [2, 'left'], [3, 'right']]);
    expect([i.isDown('jump'), i.isDown('left'), i.isDown('right')]).toEqual([true, true, true]);
    f.sync([[2, 'left']]);
    expect([i.isDown('jump'), i.isDown('left'), i.isDown('right')]).toEqual([false, true, false]);
  });

  it('does not press again for a finger that stays put', () => {
    const { i, f } = pad();
    f.sync([[1, 'right']]);
    expect(i.takePress('right')).toBe(true);
    f.sync([[1, 'right']]);
    f.sync([[1, 'right'], [2, 'jump']]);
    expect(i.takePress('right')).toBe(false);
  });

  // The bug: a phone drops the "finger lifted" event, and the button never answers again.
  it('lets go of a finger whose lift was never reported, at the next touch', () => {
    const { i, f } = pad();
    f.sync([[1, 'right'], [2, 'left']]);
    i.takePress('right');
    // Finger 1 lifted and nobody said so. Finger 3 now taps jump.
    f.sync([[2, 'left'], [3, 'right']]);
    expect(i.takePress('right')).toBe(true);
    f.sync([[2, 'left']]);
    expect(i.isDown('right')).toBe(false);
  });

  it('gives the button to the finger that lands on it, even with a stale one still listed', () => {
    const { i, f } = pad();
    f.at(1, 'right');
    i.takePress('right');
    // Finger 1 is gone but was never lifted here. A new finger taps jump twice.
    f.at(2, 'right');
    expect(i.takePress('right')).toBe(true);
    f.lift(2);
    expect(i.isDown('right')).toBe(false);
    f.at(3, 'right');
    expect(i.takePress('right')).toBe(true);
    f.lift(3);
    expect(i.isDown('right')).toBe(false);
  });

  it('keeps quiet about a finger that lost its button to a newer one', () => {
    const { i, f } = pad();
    f.at(1, 'right');
    f.at(2, 'right');
    i.takePress('right');
    f.at(1, 'right');
    expect(i.takePress('right')).toBe(false);
    f.lift(1);
    expect(i.isDown('right')).toBe(true);
    f.lift(2);
    expect(i.isDown('right')).toBe(false);
  });

  it('stays quiet for a finger that was down while everything was released', () => {
    const { i, f } = pad();
    f.sync([[1, 'left']]);
    i.releaseAll();
    i.flush();
    f.sync([[1, 'left']]);
    expect(i.isDown('left')).toBe(false);
    f.sync([]);
    f.sync([[2, 'left']]);
    expect(i.takePress('left')).toBe(true);
  });
});
