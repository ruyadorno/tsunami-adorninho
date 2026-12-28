import { STEP } from '../tuning';
import type { Level } from './level';
import { type Buttons, type Run, begin, step } from './run';

/**
 * A way through a level, as somebody would say it: be at this x by this y, and jump here. The
 * bot plays it with the game's own rules, which is how a test knows a level can be finished.
 */
export interface Way {
  /** Where to be across the level, by how far down it: [y, x]. */
  line: ReadonlyArray<readonly [number, number]>;
  /** Where to press Jump, and for how long to hold it. */
  jumps?: ReadonlyArray<readonly [number, number]>;
}

/** The buttons the bot presses in this step. `held` is what it pressed in the step before. */
export function botButtons(run: Run, way: Way, held: Buttons): Buttons {
  const next = way.line.find(([y]) => y >= run.y) ?? way.line[way.line.length - 1]!;
  const dx = next[1] - run.x;
  // It lets go early enough for the turn to die out where it wants to be.
  const coast = (run.vx * Math.abs(run.vx)) / (2 * 560);
  const want = dx - coast;
  const left = want < -3;
  const right = want > 3;
  const jump = (way.jumps ?? []).some(([y, hold]) => run.y >= y && run.y < y + Math.max(2, hold * 60));
  return { left, right, jump, pressed: { left: left && !held.left, right: right && !held.right, jump: jump && !held.jump } };
}

/** Plays a level along a way until it ends one way or the other, or `seconds` have gone by. */
export function play(level: Level, way: Way, seconds = 90): Run {
  const run = begin(level);
  let held: Buttons = { left: false, right: false, jump: false, pressed: { left: false, right: false, jump: false } };
  for (let i = 0; i < seconds / STEP && run.mode !== 'safe' && run.mode !== 'caught'; i++) {
    held = botButtons(run, way, held);
    step(run, held);
  }
  return run;
}
