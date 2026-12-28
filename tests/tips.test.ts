import { describe, expect, it } from 'vitest';
import { play } from '../src/game/bot';
import type { Run } from '../src/game/run';
import { type TipId, TIPS } from '../src/levels/tips';
import { WORDS } from '../src/strings';

/** What each page of TIPS has to show for itself. */
const SHOWS: Readonly<Record<TipId, (run: Run) => boolean>> = {
  steer: (run) => run.stats.pao >= 10,
  hop: (run) => run.stats.jumps >= 2 && run.stats.pao >= 3,
  wake: (run) => run.line.length === 2,
  crate: (run) => run.stats.crates >= 2 && run.frozen > 0,
  bounce: (run) => run.stats.bounces === 1,
  spin: (run) => run.stats.spins >= 2 && run.stats.dodges >= 2,
  flip: (run) => run.stats.flips === 1 && run.stats.flipLine === 1,
  leap: (run) => run.stats.leaps === 1,
};

describe('the tips', () => {
  it('has a page of words for every tip, in order', () => {
    expect(TIPS.map((t) => t.id)).toEqual(Object.keys(WORDS.en.tips.pages));
  });

  it.each(TIPS.map((t) => [t.id, t] as const))('%s shows its move and trips on nothing', (id, tip) => {
    const run = play(tip.level, tip.way, tip.long);
    expect(run.stats.stumbles).toBe(0);
    expect(SHOWS[id](run), JSON.stringify({ ...run.stats, line: run.line.length, x: Math.round(run.x), y: Math.round(run.y) })).toBe(true);
  });
});
