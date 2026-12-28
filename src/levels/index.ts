import type { Level } from '../game/level';
import { LEVEL_1 } from './level1';

/** Every level there is, in order. */
export const LEVELS: readonly Level[] = [LEVEL_1];

export const levelByNumber = (n: number): Level => LEVELS.find((l) => l.n === n) ?? LEVEL_1;
