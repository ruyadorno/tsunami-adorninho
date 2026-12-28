import type { Way } from '../game/bot';

/** A way through each level that wakes everybody and trips on nothing, for the tests and for the tips. */
export const WAYS: Readonly<Record<number, Way>> = {
  1: {
    line: [
      [290, 112],
      [380, 164],
      [540, 172],
      [690, 122],
      [800, 74],
      [880, 110],
      [1010, 120],
      [1120, 150],
      [1320, 118],
    ],
    jumps: [
      [962, 0.3],
    ],
  },
};
