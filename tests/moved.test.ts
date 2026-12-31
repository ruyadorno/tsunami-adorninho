import { describe, expect, it } from 'vitest';
import { LEVEL_COUNT, movedByLevel, movedGame, movedLevel, movedReached } from '../src/game/moved';
import { LEVELS } from '../src/levels';

describe('what was kept when the game had twelve levels', () => {
  it('has a level of now for each level of then, in the same order and the same place', () => {
    expect(LEVELS).toHaveLength(LEVEL_COUNT);
    const now = Array.from({ length: 12 }, (_, i) => movedLevel(i + 1)!);
    expect(new Set(now).size).toBe(12);
    for (let i = 1; i < now.length; i++) expect(now[i]).toBeGreaterThan(now[i - 1]!);
    expect(now[0]).toBe(1);
    expect(now[11]).toBe(LEVEL_COUNT);
    expect(movedLevel(13)).toBeUndefined();
  });

  it('carries the hibiscus and the best scores to the new numbers', () => {
    expect(movedByLevel({ 1: 3, 5: 2, 12: 1, 13: 3, x: 2, 2: 'three' })).toEqual({ 1: 3, 8: 2, 21: 1 });
    expect(movedByLevel(null)).toEqual({});
  });

  it('opens the board no further than the first level that is new', () => {
    expect(movedReached(3)).toBe(3);
    expect(movedReached(12)).toBe(5);
    expect(movedReached('x')).toBe(1);
  });

  it('goes on with a game only where the levels are the ones it knew', () => {
    const game = { level: 4, lives: 2, score: 100 };
    expect(movedGame(game)).toBe(game);
    expect(movedGame({ ...game, level: 5 })).toBeNull();
    expect(movedGame(undefined)).toBeNull();
  });
});
