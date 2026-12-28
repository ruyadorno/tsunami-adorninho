import { describe, expect, it } from 'vitest';
import { sideFor, standingOf } from '../src/game/afloat';
import { LEVELS } from '../src/levels';

describe('people afloat', () => {
  const kiosk = { x0: 10, x1: 70, y0: 300, y1: 372 };
  const house = { x0: 150, x1: 240, y0: 250, y1: 400 };

  it('drift to the nearer side when nothing stands there', () => {
    expect(sideFor(60, 300, [])).toBe(-1);
    expect(sideFor(180, 300, [])).toBe(1);
  });

  it('go to the other side when something stands on the nearer one', () => {
    expect(sideFor(90, 320, [kiosk])).toBe(1);
    expect(sideFor(100, 320, [house])).toBe(-1);
  });

  it('take no notice of what the water has left behind or is still far from', () => {
    expect(sideFor(90, 420, [kiosk])).toBe(-1);
    expect(sideFor(90, 100, [kiosk])).toBe(-1);
  });

  it('go back out to sea between two walls', () => {
    expect(sideFor(110, 320, [kiosk, house])).toBe(0);
  });

  it('knows what stands in every level: tall things, and the houses of the village', () => {
    for (const level of LEVELS) expect(standingOf(level).length, `level ${level.n}`).toBeGreaterThan(0);
    const village = LEVELS[9]!;
    expect(standingOf(village).length).toBeGreaterThan(village.things.filter((t) => t.kind === 'tall').length);
  });
});
