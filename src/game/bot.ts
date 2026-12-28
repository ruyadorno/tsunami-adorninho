import { STEP } from '../tuning';
import type { Level } from './level';
import { type Buttons, IDLE, type Run, begin, step } from './run';

/**
 * A way through a level. Either as somebody would say it (be at this x by this y, and jump
 * here), or as the buttons themselves, step by step, which is how the solver writes down what it
 * found (`tools/levels/solve.mjs`). The bot plays it with the game's own rules, which is how a
 * test knows a level can be finished.
 */
export interface Way {
  /** Where to be across the level, by how far down it: [y, x]. */
  line?: ReadonlyArray<readonly [number, number]>;
  /** Where to press Jump, and for how long to hold it. */
  jumps?: ReadonlyArray<readonly [number, number]>;
  /** The buttons held, as runs of steps: [how many steps, which buttons]. Left is 1, Jump is 2, Right is 4. */
  keys?: ReadonlyArray<readonly [number, number]>;
}

export const KEY = { left: 1, jump: 2, right: 4 } as const;

/** The buttons of one step from what is held now and what was held the step before. */
export function held(mask: number, before: Buttons): Buttons {
  const left = (mask & KEY.left) !== 0;
  const jump = (mask & KEY.jump) !== 0;
  const right = (mask & KEY.right) !== 0;
  return { left, right, jump, pressed: { left: left && !before.left, right: right && !before.right, jump: jump && !before.jump } };
}

/** The buttons the bot presses in this step. `before` is what it pressed in the step before, `n` how many steps it has played. */
export function botButtons(run: Run, way: Way, before: Buttons, n = Math.round(run.t / STEP)): Buttons {
  if (way.keys) {
    let left = n;
    for (const [steps, mask] of way.keys) {
      if (left < steps) return held(mask, before);
      left -= steps;
    }
    return held(0, before);
  }
  const line = way.line ?? [];
  const next = line.find(([y]) => y >= run.y) ?? line[line.length - 1] ?? [0, run.x];
  const dx = next[1] - run.x;
  // It lets go early enough for the turn to die out where it wants to be.
  const coast = (run.vx * Math.abs(run.vx)) / (2 * 560);
  const want = dx - coast;
  const jump = (way.jumps ?? []).some(([y, hold]) => run.y >= y && run.y < y + Math.max(2, hold * 60));
  return held((want < -3 ? KEY.left : 0) | (want > 3 ? KEY.right : 0) | (jump ? KEY.jump : 0), before);
}

/** Plays a level along a way until it ends one way or the other, or `seconds` have gone by. */
export function play(level: Level, way: Way, seconds = 90): Run {
  const run = begin(level);
  let before: Buttons = IDLE;
  for (let i = 0; i < seconds / STEP && run.mode !== 'safe' && run.mode !== 'caught'; i++) {
    before = botButtons(run, way, before, i);
    step(run, before);
  }
  return run;
}
