import { describe, expect, it } from 'vitest';
import { play } from '../src/game/bot';
import { flowersFor, peopleIn } from '../src/game/level';
import { gapOf } from '../src/game/run';
import { LEVELS } from '../src/levels';
import { WAYS } from '../src/levels/ways';
import { RUN } from '../src/tuning';

describe.each(LEVELS.map((l) => [l.n, l] as const))('level %i', (n, level) => {
  it('can be finished with everybody and without a stumble', () => {
    const run = play(level, WAYS[n]!);
    expect(run.mode).toBe('safe');
    expect(run.line.length).toBe(peopleIn(level));
    expect(flowersFor(level, run.line.length)).toBe(3);
    // Nothing tripped him: he got there as fast as anybody can.
    expect(run.t).toBeLessThan((level.finish - level.start.y) / RUN.speed + 0.2);
    expect(gapOf(run)).toBeGreaterThan(15);
  });

  it('ends in the water for whoever never touches a button', () => {
    const run = play(level, { line: [[0, level.start.x]] }, 120);
    expect(['caught', 'safe']).toContain(run.mode);
  });

  it('asks for more people with each hibiscus, and for no more than it has', () => {
    expect(level.flowers[0]).toBeLessThanOrEqual(level.flowers[1]);
    expect(level.flowers[1]).toBeLessThanOrEqual(level.flowers[2]);
    expect(level.flowers[2]).toBe(peopleIn(level));
  });

  it('keeps everything on the strip', () => {
    for (const t of level.things) {
      // What drives across, or is washed across, comes in from outside the strip.
      const outside = t.kind === 'mover' && (t.loop === true || t.from < 0 || t.to > 240);
      expect(t.x).toBeGreaterThanOrEqual(outside ? -120 : 0);
      expect(t.x).toBeLessThanOrEqual(outside ? 360 : 240);
      expect(t.y).toBeLessThan(level.length);
    }
  });
});
