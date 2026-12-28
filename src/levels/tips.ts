import type { Way } from '../game/bot';
import type { Level } from '../game/level';
import { crate, level, low, parasol, person, trail, walker } from './kit';

/**
 * The pages of TIPS: a move each, on a stretch of sand with what the move is for, and the
 * buttons that show it. The bot plays them with the game's own rules, over and over, and
 * `tests/tips.test.ts` checks that each one still shows what it says.
 */
export type TipId = 'steer' | 'hop' | 'wake' | 'crate' | 'bounce' | 'spin' | 'flip' | 'leap';

export interface Tip {
  id: TipId;
  level: Level;
  way: Way;
  /** Seconds it is shown for before it starts over. */
  long: number;
}

const sand = (things: Level['things']): Level => level({ n: 0, place: 'seafront', hour: 'morning', finish: 1000, wave: 54, gap: 20, teaches: [], ground: [['sand', 0]], things });
/** The buttons: Left 1, Jump 2, Right 4. */
const L = 1;
const J = 2;
const R = 4;

export const TIPS: readonly Tip[] = [
  {
    id: 'steer',
    level: sand([...trail(120, 215, 120, 255, 3), ...trail(172, 305, 172, 355, 4), ...trail(76, 410, 76, 460, 4)]),
    way: { line: [[258, 120], [358, 172], [462, 76], [999, 120]] },
    long: 5.6,
  },
  {
    id: 'hop',
    level: sand([low('castle', 120, 290), ...trail(120, 330, 120, 370, 3), low('lounger', 120, 420)]),
    way: { keys: [[113, 0], [5, J], [122, 0], [18, J], [120, 0]] },
    long: 5.4,
  },
  {
    id: 'wake',
    level: sand([person('banhista', 'sleep', 170, 290), person('turista', 'selfie', 66, 400)]),
    way: { keys: [[70, 0], [30, R], [50, 0], [52, L], [140, 0]] },
    long: 5.6,
  },
  {
    id: 'crate',
    level: sand([crate(108, 300), crate(132, 300), crate(120, 420, 'freeze')]),
    way: { keys: [[106, 0], [16, J], [104, 0], [16, J], [120, 0]] },
    long: 5.8,
  },
  {
    id: 'bounce',
    level: sand([parasol('red', 120, 300), ...trail(120, 330, 120, 370, 3)]),
    way: { keys: [[112, 0], [16, J], [200, 0]] },
    long: 5,
  },
  {
    id: 'spin',
    level: sand([walker('crab', 300, 70, 170, 34), walker('crab', 312, 170, 70, 30), walker('crab', 424, 112, 172, 30)]),
    way: { keys: [[126, 0], [2, R], [4, 0], [2, R], [112, 0], [2, L], [4, 0], [2, L], [120, 0]] },
    long: 5.8,
  },
  {
    id: 'flip',
    level: sand([person('menina', 'idle', 146, 230), crate(96, 330), crate(120, 330), crate(144, 330)]),
    way: { keys: [[136, 0], [12, J], [3, 0], [12, J], [200, 0]] },
    long: 5.4,
  },
  {
    id: 'leap',
    level: sand([low('castle-big', 150, 330), low('castle', 180, 334), low('castle-big', 210, 330), ...trail(150, 300, 214, 360, 4)]),
    way: { keys: [[116, 0], [2, R], [4, 0], [2, R], [5, 0], [8, J], [200, 0]] },
    long: 5,
  },
];
