import type { Way } from '../game/bot';

/**
 * A way through each level that wakes everybody and trips on nothing, for the tests. Each is the
 * buttons held, as runs of steps: [how many steps, which buttons], with Left 1, Jump 2 and Right 4.
 * Written by `node tools/levels/solve.mjs`: do not edit it by hand, run that again.
 */
export const WAYS: Readonly<Record<number, Way>> = {
  1: { keys: [[24,4],[312,0],[8,4],[68,1],[4,3],[5,0],[43,2],[4,4],[20,2],[1,0],[35,2],[8,1],[32,2],[1,0],[39,2],[236,0],[52,4],[32,2],[1,0],[39,2],[188,1]] },
};
