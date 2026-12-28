import type { Level } from '../game/level';
import { LEVEL_1, LEVEL_2, LEVEL_3, LEVEL_4 } from './seafront';
import { LEVEL_5, LEVEL_6, LEVEL_7, LEVEL_8 } from './street';
import { LEVEL_9, LEVEL_10, LEVEL_11, LEVEL_12 } from './village';

/** Every level there is, in order. */
export const LEVELS: readonly Level[] = [LEVEL_1, LEVEL_2, LEVEL_3, LEVEL_4, LEVEL_5, LEVEL_6, LEVEL_7, LEVEL_8, LEVEL_9, LEVEL_10, LEVEL_11, LEVEL_12];

export const levelByNumber = (n: number): Level => LEVELS.find((l) => l.n === n) ?? LEVEL_1;
