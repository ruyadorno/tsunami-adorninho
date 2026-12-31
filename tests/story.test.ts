import { describe, expect, it } from 'vitest';
import { turn } from '../src/game/story';
import { STORY } from '../src/tuning';

const SIDE = { side: true, jump: false };
const JUMP = { side: false, jump: true };
const NONE = { side: false, jump: false };

describe('the pages of the story', () => {
  it('does nothing without a press, or with one that comes with the page', () => {
    expect(turn('ending', NONE, 5, true)).toBe('stay');
    expect(turn('intro', JUMP, STORY.guard / 2, true)).toBe('stay');
    expect(turn('intro', SIDE, STORY.guard / 2, false)).toBe('stay');
  });

  it('lets the opening be skipped with a side button, and read with Jump', () => {
    expect(turn('intro', SIDE, 0.5, false)).toBe('leave');
    expect(turn('intro', JUMP, 0.5, false)).toBe('write');
    expect(turn('intro', JUMP, 0.5, true)).toBe('next');
  });

  it('never skips the ending: every button turns its pages, one at a time', () => {
    for (const press of [SIDE, JUMP]) {
      expect(turn('ending', press, 0.5, false)).toBe('write');
      expect(turn('ending', press, STORY.hold + 0.1, true)).toBe('next');
    }
  });

  it('keeps a picture of the ending up for a while, however fast the presses come', () => {
    expect(turn('ending', JUMP, STORY.hold - 0.1, true)).toBe('stay');
    expect(turn('ending', SIDE, STORY.hold - 0.1, true)).toBe('stay');
  });
});
